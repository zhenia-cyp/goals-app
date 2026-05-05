from typing import List, Optional
from fastapi import Depends
from sqlalchemy.orm import Session
from db.database import get_session
from models import Goal
from repositories.goals import GoalRepository, StepRepository
from repositories.unit_of_work import get_unit_of_work, UnitOfWork
from schemas.goal import GoalResponse, GoalStepsResponse, StepResponse
from datetime import datetime, timedelta
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials



def get_goal_repository(session: Session = Depends(get_session)) -> GoalRepository:
    return GoalRepository(session)


class GoalService:
    """service class responsible for managing goal operations"""

    def __init__(self, uow: UnitOfWork = Depends(get_unit_of_work)):
        self.uow = uow

    def create(self, user_id: int, document: dict) -> GoalResponse:
        """returns the goal's schema"""
        with self.uow:
            goal = self.uow.goal_repository.create(user_id, document)
            steps_text = [step.text for step in goal.steps]
            return GoalResponse(
                id=goal.id,
                text=goal.text,
                steps=steps_text
            )


    def all(self, current_user):
        with self.uow:
            goals = self.uow.goal_repository.all(current_user)
            result = []
            for goal in goals:
                steps_data = [
                    StepResponse(id=step.id,
                                 text=step.text,
                                 status=step.status

                                 )
                    for step in goal.steps
                ]
                result.append(
                    GoalStepsResponse(
                        id=goal.id,
                        text=goal.text,
                        steps=steps_data,
                    )
                )

            return result


    def get_by_id(self, goal_id) -> GoalResponse:
        with self.uow:
            goal = self.uow.goal_repository.get_by_id(goal_id)
            steps_text = [step.text for step in goal.steps]
            return GoalResponse(
                id=goal.id,
                text=goal.text,
                steps=steps_text
            )


    def get_by_user_id(self, user_id: int) -> GoalResponse | None:
        with self.uow:
            goal = self.uow.goal_repository.get_by_user_id(user_id)
            if not goal:
                return None
            steps_text = [step.text for step in goal.steps]
            return GoalResponse(
                id=goal.id,
                text=goal.text,
                steps=steps_text
            )


    def get_all_goals_for_user(self, current_user) -> List[Goal]:
        with self.uow:
            return self.uow.goal_repository.all(current_user)


    def get_full_goal_by_id(self, goal_id: int, user_id: int) -> Goal | None:
        with self.uow:
            return self.uow.goal_repository.get_by_goal_id_and_user_id(goal_id, user_id)


    def prepare_events(self, goal:Goal, only_step_ids: Optional[List[int]] = None) -> List[dict]:
        with self.uow:
            events = []
            day_to_steps = {}
            for step in goal.steps:
                if only_step_ids and step.id not in only_step_ids:
                    continue
                if not step.schedules:
                    continue
                for sched in step.schedules:
                    day = sched.day_of_week
                    if day not in day_to_steps:
                        day_to_steps[day] = []
                    day_to_steps[day].append((step, sched))

            step_id_to_index = {
                step.id: index
                for index, step in enumerate(
                    sorted(goal.steps, key=lambda s: s.id)
                )
            }


            for day, steps in day_to_steps.items():
                for step, sched in steps:
                    i = step_id_to_index.get(step.id, 0)
                    base_date = goal.start_day + timedelta(weeks=i)

                    goal_weekday_index = base_date.weekday()
                    target_weekday_index = self.get_weekday_index(day)
                    day_offset = (target_weekday_index - goal_weekday_index + 7) % 7
                    final_event_date = base_date + timedelta(days=day_offset)

                    start_datetime = datetime.combine(final_event_date, sched.from_time)
                    end_datetime = datetime.combine(final_event_date, sched.to_time)

                    event = {
                        "summary": step.text,
                        "description": f"Ціль: {goal.text}",
                        "start": {
                            "dateTime": start_datetime.isoformat(),
                            "timeZone": goal.time_zone
                        },
                        "end": {
                            "dateTime": end_datetime.isoformat(),
                            "timeZone": goal.time_zone
                        }
                    }
                    events.append(event)

            return events


    def get_weekday_index(self, weekday: str) -> int:
        days = {
            "Monday": 0,
            "Tuesday": 1,
            "Wednesday": 2,
            "Thursday": 3,
            "Friday": 4,
            "Saturday": 5,
            "Sunday": 6
        }
        return days.get(weekday, 0)


    def events_exist_in_google_calendar(self,goal: Goal, credentials: Credentials) -> bool:
        service = build("calendar", "v3", credentials=credentials)
        time_min = goal.start_day.strftime("%Y-%m-%dT00:00:00Z")
        time_max = (goal.start_day + timedelta(weeks=10)).strftime("%Y-%m-%dT23:59:59Z")

        events_result = service.events().list(
            calendarId='primary',
            timeMin=time_min,
            timeMax=time_max,
            singleEvents=True,
            orderBy='startTime'
        ).execute()

        google_events = events_result.get('items', [])

        for step in goal.steps:
            for event in google_events:
                if step.text in event.get('summary', ''):
                    return True

        return False


    def get_full_goal_by_id_for_step(self, step_id: int, user_id: int) -> Goal | None:
        with self.uow:
            return self.uow.goal_repository.get_goal_with_all_steps_by_step_id(step_id, user_id)


    def delete(self, goal_id: int, user_id: int) -> bool:
        with self.uow:
            goal = self.uow.goal_repository.delete(goal_id, user_id)
            if not goal:
                return False
        return True