from fastapi import Depends
from sqlalchemy.orm import Session

from db.database import get_session
from repositories.goals import GoalRepository, StepRepository, ScheduleRepository


class UnitOfWork:
    """Unit of Work pattern implementation for managing transactions"""

    def __init__(self, session: Session = Depends(get_session)):
        self.session = session
        self.goal_repository = GoalRepository(session)
        self.step_repository = StepRepository(session)
        self.schedule_repository = ScheduleRepository(session)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.rollback()
        else:
            self.commit()

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()


def get_unit_of_work(session: Session = Depends(get_session)) -> UnitOfWork:
    return UnitOfWork(session)