from datetime import timedelta
from typing import List
from fastapi import APIRouter, Depends,  HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from models import User
from repositories.unit_of_work import get_unit_of_work, UnitOfWork
from routers.steps import get_step_service
from schemas.step import CalendarData, GoogleCalendarEvent, StepExportRequest
from services.collector import CollectorService, get_collector_service
from services.goals import GoalService, get_goal_repository
from services.steps import StepService
from services.users import UserService, get_user_repository
from repositories.users import UserRepository
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from core.config import settings
from utils.dependensies import get_user_goals, get_current_user

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login/")

goal_router = APIRouter(
    prefix="/goals",
    tags=["goals"],
)


def get_user_service(repository: UserRepository = Depends(get_user_repository)):
    return UserService(repository)


def get_goal_service(uow: UnitOfWork = Depends(get_unit_of_work)) -> GoalService:
    return GoalService(uow)

@goal_router.post("/create/")
async def create_goal(goal: CalendarData,token: str = Depends(oauth2_scheme),
                      service: UserService = Depends(get_user_service),
                      goal_service: GoalService = Depends(get_goal_service),
                      collector_service: CollectorService = Depends(get_collector_service),
                        ):
    """returns steps to achieve a goal"""
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    steps = goal_service.create(current_user.id, goal.model_dump())
    if not steps:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create goal",
        )
    collector_service.delete(current_user.id)
    return steps


@goal_router.get("/all/")
def goals_by_user(token: str = Depends(oauth2_scheme),
                      service: UserService = Depends(get_user_service),
                      goal_service: GoalService = Depends(get_goal_service),
                      ):
    """returns all goals by current_user"""
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    goals = goal_service.all(current_user)
    return goals


@goal_router.get("/goal_id/")
def goals_by_user(goal_id: int, token: str = Depends(oauth2_scheme),
                      service: UserService = Depends(get_user_service),
                      goal_service: GoalService = Depends(get_goal_service)):
    """returns a goal by id"""
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    goal = goal_service.get_by_id(goal_id)
    return goal


@goal_router.post("/{goal_id}/export/calendar/", response_model=List[GoogleCalendarEvent])
def export_data(goal_id: int, token: str = Depends(oauth2_scheme),
                      service: UserService = Depends(get_user_service),
                      goal_service: GoalService = Depends(get_goal_service)
                        ):
    """returns steps to achieve a goal"""
    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not current_user.google_access_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google access token is missing"
        )
    goal = goal_service.get_full_goal_by_id(goal_id, current_user.id)
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    creds = Credentials(token=current_user.google_access_token)
    events = goal_service.prepare_events(goal)
    google_service = build("calendar", "v3", credentials=creds)
    created_events = []
    for event in events:
        try:
            created = google_service.events().insert(calendarId="primary", body=event).execute()
            created_events.append(created)
        except Exception as e:
            print(f"Failed to create event '{event.get('summary')}': {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create event '{event.get('summary')}' in Google Calendar. Error: {str(e)}"
            )
    return created_events


@goal_router.post("/{goal_id}/export/selected/", response_model=List[GoogleCalendarEvent])
def export_selected_steps(goal_id: int,
                          payload: StepExportRequest,
                          token: str = Depends(oauth2_scheme),
                          service: UserService = Depends(get_user_service),
                          goal_service: GoalService = Depends(get_goal_service)):

    current_user = service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not current_user.google_access_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google access token is missing"
        )
    goal = goal_service.get_full_goal_by_id(goal_id, current_user.id)
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )

    creds = Credentials(
        token=current_user.google_access_token,
        refresh_token=current_user.google_refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        # Оновлюємо access_token у базі даних
        service.update(current_user.id, {"google_access_token": creds.token})

    goal = goal_service.get_full_goal_by_id(goal_id, current_user.id)
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    events = goal_service.prepare_events(goal, only_step_ids=payload.step_ids)
    google_service = build("calendar", "v3", credentials=creds)
    created_events = []
    for event in events:
        try:
            created = google_service.events().insert(calendarId="primary", body=event).execute()
            created_events.append(created)
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to create event: {str(e)}")
    return created_events


@goal_router.get("/calendar/steps/exists/")
def check_steps_in_calendar(token: str = Depends(oauth2_scheme),
                            service: UserService = Depends(get_user_service),
                            goal_service: GoalService = Depends(get_goal_service)):

    current_user = service.get_user_by_token(token)
    if not current_user or not current_user.google_access_token:
        raise HTTPException(status_code=401, detail="Unauthorized or missing Google token")

    creds = Credentials(
        token=current_user.google_access_token,
        refresh_token=current_user.google_refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
    )
    steps_status = []
    goals = goal_service.get_all_goals_for_user(current_user)
    service_gc = build("calendar", "v3", credentials=creds)

    time_min = min(goal.start_day for goal in goals).strftime("%Y-%m-%dT00:00:00Z")
    time_max = (max(goal.start_day for goal in goals) + timedelta(weeks=10)).strftime("%Y-%m-%dT23:59:59Z")

    events = service_gc.events().list(
        calendarId='primary',
        timeMin=time_min,
        timeMax=time_max,
        singleEvents=True,
        orderBy='startTime'
    ).execute().get("items", [])

    for goal in goals:
        for step in goal.steps:
            found = any(step.text in event.get("summary", "") for event in events)
            steps_status.append({
                "step_id": step.id,
                "exists": found
            })

    return steps_status


@goal_router.post("/calendar/step/delete/{step_id}/")
def delete_step_from_calendar(
    step_id: int,
    token: str = Depends(oauth2_scheme),
    service: UserService = Depends(get_user_service),
    goal_service: GoalService = Depends(get_goal_service),
     ):
    current_user = service.get_user_by_token(token)
    if not current_user or not current_user.google_access_token:
        raise HTTPException(status_code=401, detail="Unauthorized or missing Google token")

    step = goal_service.uow.step_repository.get_by_id(step_id)
    goal = step.goal if step else None
    if not step or goal.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Step not found")

    creds = Credentials(token=current_user.google_access_token,
                refresh_token=current_user.google_refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=settings.GOOGLE_CLIENT_ID,
                client_secret=settings.GOOGLE_CLIENT_SECRET)
    service_gc = build("calendar", "v3", credentials=creds)
    try:
        time_min = goal.start_day.strftime("%Y-%m-%dT00:00:00Z")
        time_max = (goal.start_day + timedelta(weeks=10)).strftime("%Y-%m-%dT23:59:59Z")
        events = service_gc.events().list(
            calendarId='primary',
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True,
            orderBy='startTime'
        ).execute().get("items", [])

        for event in events:
            if step.text in event.get("summary", ""):
                service_gc.events().delete(calendarId='primary', eventId=event["id"]).execute()
                return {"detail": "Event deleted"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"detail": "Event not found"}


@goal_router.post("/calendar/step/restore/{step_id}/")
def restore_step_to_calendar(
    step_id: int,
    token: str = Depends(oauth2_scheme),
    service: UserService = Depends(get_user_service),
    goal_service: GoalService = Depends(get_goal_service),
    step_service: StepService = Depends(get_step_service)
):
    current_user = service.get_user_by_token(token)
    if not current_user or not current_user.google_access_token:
        raise HTTPException(status_code=401, detail="Unauthorized or missing Google token")

    step = step_service.get_by_id(step_id)
    if not step:
        raise HTTPException(status_code=404, detail="Step not found")

    goal = goal_service.get_full_goal_by_id(step.goal_id, current_user.id)
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    creds = Credentials(
        token=current_user.google_access_token,
        refresh_token=current_user.google_refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET
    )
    google_service = build("calendar", "v3", credentials=creds)
    events = goal_service.prepare_events(goal, only_step_ids=[step_id])

    created = []
    for event in events:
        created.append(google_service.events().insert(calendarId="primary", body=event).execute())
    return created


@goal_router.delete("/delete/{goal_id}/", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(
    goal_id: int,
    current_user: User = Depends(get_current_user),
    goal_service: GoalService = Depends(GoalService)
    ):
    """Deletes a goal if it belongs to the current user"""
    print('current_user: ',current_user.id)
    success = goal_service.delete(goal_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    return {"detail": "goal deleted"}


@goal_router.get("/check/")
def check_user_goals(goals = Depends(get_user_goals)):
    return {"has_goals": bool(goals)}
