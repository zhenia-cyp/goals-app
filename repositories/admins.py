from models.admins import Admin
from repositories.base import BaseRepository
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from fastapi import Depends
from sqlalchemy.orm import Session
from db.database import get_session

class AdminRepository(BaseRepository):
    """A class for performing asynchronous CRUD operations"""


    def get_by_username(self, username):
        """this method returns user by username
           or None"""
        try:
            stmt = select(Admin).filter_by(username=username)
            result = self.session.execute(stmt)
            return result.scalar_one()
        except SQLAlchemyError:
            return None


def get_admin_repository(session: Session = Depends(get_session)) -> AdminRepository:
    return AdminRepository(session)