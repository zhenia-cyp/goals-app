import json
from fastapi import Depends
from sqlalchemy.orm import Session, selectinload
from db.database import get_session
from repositories.base import BaseRepository
from models import Step, Goal, Schedule
from schemas.step import StepUpdateStatus
from utils.openapi import get_plan_from_openai
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import select
from datetime import time


class ScheduleRepository(BaseRepository):
    def create(self, schedule: Schedule):
        self.session.add(schedule)
        self.session.flush()


def get_schedule_repository(session: Session = Depends(get_session)) -> ScheduleRepository:
    return ScheduleRepository(session)


class StepRepository(BaseRepository):

    def create(self, step: Step):
        self.session.add(step)
        self.session.flush()


    def get_by_id(self, step_id):
        try:
            stmt = select(Step).where(Step.id == step_id)
            result = self.session.execute(stmt)
            return result.scalar_one()
        except SQLAlchemyError:
            return None


    def update_status(self, step_id: int, step_update: StepUpdateStatus):
        step = self.get_by_id(step_id)
        if not step:
            return None
        update_data = step_update.model_dump(exclude_unset=True)
        update_data = {key: value for key, value in update_data.items() if not key.startswith('_')}
        self.session.query(Step).filter(Step.id == step_id).update(update_data)
        self.session.flush()
        return self.get_by_id(step_id)


    def update(self, step_id: int, data: dict):
        """
        This method updates an existing step in the database.
        """
        try:
            step = self.get_by_id(step_id)
            if not step:
                return None
            for key, value in data.items():
                if hasattr(step, key):
                    setattr(step, key, value)
            self.session.flush()
            return step
        except SQLAlchemyError:
            return None


def get_step_repository(session: Session = Depends(get_session)) -> StepRepository:
    return StepRepository(session)


class GoalRepository(BaseRepository):

    def create(self, user_id: int,  document: dict) -> Goal:
        """returns the object goal with steps"""
        new_goal = Goal(user_id=user_id,
                        text=document['goal'],
                        start_day=document['day'],
                        time_zone=document['timezone'])
        self.session.add(new_goal)
        self.session.flush()
        try:
            data = get_plan_from_openai(document)
            steps = json.loads(data)
            for step in steps:
                step_object = Step(goal_id=new_goal.id, text=step['title'])
                step_repository = get_step_repository(self.session)
                step_repository.create(step_object)
                schedule_repository = get_schedule_repository(self.session)
                for day, times in step['schedule'].items():
                    schedule = Schedule(
                        step_id=step_object.id,
                        day_of_week=day,
                        from_time=time.fromisoformat(times["from_time"]),
                        to_time=time.fromisoformat(times["to_time"])
                    )
                    schedule_repository.create(schedule)

            self.session.flush()
            return new_goal
        except ValueError as e:
            raise RuntimeError(f"Failed to create steps for the goal: {e}")


    def all(self, current_user):
        """this method returns all records current user"""
        stmt = select(Goal).filter(Goal.user_id == current_user.id)
        result = self.session.execute(stmt)
        return result.scalars().all()


    def get_by_id(self, goal_id):
        """this method returns goal by id
           or None"""
        try:
            stmt = select(Goal).where(Goal.id == goal_id)
            result = self.session.execute(stmt)
            return result.scalar_one()
        except SQLAlchemyError:
            return None


    def get_by_user_id(self, user_id: int) -> Goal | None:
        try:
            return self.session.query(Goal).filter(Goal.user_id == user_id).first()
        except SQLAlchemyError:
            return None


    def get_by_goal_id_and_user_id(self, goal_id: int, user_id: int) -> Goal | None:
        try:
            return (
                self.session.query(Goal)
                .filter(Goal.id == goal_id, Goal.user_id == user_id)
                .options(selectinload(Goal.steps).selectinload(Step.schedules))
                .first()
            )
        except SQLAlchemyError:
            return None


    def get_goal_with_all_steps_by_step_id(self, step_id: int, user_id: int) -> Goal | None:
        try:
            step = self.session.query(Step).filter(Step.id == step_id).first()
            if not step:
                return None
            return (
                self.session.query(Goal)
                .filter(Goal.id == step.goal_id, Goal.user_id == user_id)
                .options(selectinload(Goal.steps).selectinload(Step.schedules))
                .first()
            )
        except SQLAlchemyError:
            return None


    def delete(self, goal_id: int, user_id: int) -> bool:
        try:
            goal = self.session.query(Goal).filter(
                Goal.id == goal_id, Goal.user_id == user_id
            ).first()
            if not goal:
                return False

            self.session.delete(goal)
            self.session.flush()
            return True
        except SQLAlchemyError:
            self.session.rollback()
            return False




