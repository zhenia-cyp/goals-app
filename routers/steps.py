from fastapi import APIRouter, Depends, HTTPException, status
from repositories.goals import StepRepository, get_step_repository
from schemas.step import StepUpdateStatus, StepSchedule
from services.steps import StepService
from fastapi.security import OAuth2PasswordBearer
from repositories.users import UserRepository
from services.users import UserService, get_user_repository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login/")

step_router = APIRouter(prefix="/steps", tags=["steps"])


def get_step_service(repository: StepRepository = Depends(get_step_repository)):
    return StepService(repository)

def get_user_service(repository: UserRepository = Depends(get_user_repository)):
    return UserService(repository)


@step_router.patch("/{step_id}/status/")
def update_step_status(step_id: int, step_update: StepUpdateStatus,
                       service: StepService = Depends(get_step_service),
                       user_service: UserService = Depends(get_user_service),
                       token: str = Depends(oauth2_scheme)):
    """updates the status of a step"""
    current_user = user_service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    step = service.get_by_id(step_id)
    if not step:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Step not found")
    updated_step = service.update_status(step_id, step_update)
    if not updated_step:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Step not found after attempt update ")
    return updated_step



@step_router.patch("/save/schedule/")
def save_step_schedule(
    data: StepSchedule,
    token: str = Depends(oauth2_scheme),
    user_service: UserService = Depends(get_user_service),
    step_service: StepService = Depends(get_step_service)
     ):
    current_user = user_service.get_user_by_token(token)
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    step = step_service.get_by_id(data.step_id)
    if not step:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Step not found")



