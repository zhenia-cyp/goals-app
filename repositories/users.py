from fastapi import Depends
from sqlalchemy import select, delete
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from db.database import get_session
from models.users import User
from repositories.base import BaseRepository
from sqlalchemy.exc import IntegrityError


class UserRepository(BaseRepository):
    """A class for performing asynchronous CRUD operations"""


    def get_by_id(self, user_id):
        """this method returns user by id
           or None"""
        try:
            stmt = select(User).where(User.id==user_id)
            result = self.session.execute(stmt)
            return result.scalar_one()
        except SQLAlchemyError:
            return None


    def create(self, data: dict):
        """this method creates a new user in the database"""
        try:
            new_data = User(**data)
            self.session.add(new_data)
            self.session.commit()
            self.session.refresh(new_data)
            return new_data
        except IntegrityError:
            self.session.rollback()
            return None


    def update(self, user_id: int, data: dict):

        """
        This method updates an existing user in the database.
        """
        try:
            user = self.get_by_id(user_id)
            if not user:
                return None
            for key, value in data.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            self.session.commit()
            self.session.refresh(user)
            return user
        except SQLAlchemyError:
            self.session.rollback()
            return None


    def all(self):
        """this method returns all records from the database"""
        stmt = select(User)
        result = self.session.execute(stmt)
        return result.scalars().all()



    def delete(self, user_id: int):
        """his method deletes a record from the database by id """
        stmt = delete(User).where(User.id == user_id)
        self.session.execute(stmt)
        self.session.commit()
        return True


    def get_by_email(self, email):
        """this method returns user by email
           or None"""
        try:
            stmt = select(User).filter_by(email=email)
            result = self.session.execute(stmt)
            return result.scalar_one()
        except SQLAlchemyError:
            return None


    def get_by_username(self, username):
        """this method returns user by username
           or None"""
        try:
            stmt = select(User).filter_by(username=username)
            result = self.session.execute(stmt)
            return result.scalar_one()
        except SQLAlchemyError:
            return None


def get_user_repository(session: Session = Depends(get_session)) -> UserRepository:
    return UserRepository(session)