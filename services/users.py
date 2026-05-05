from typing import List
from core.config import settings
from fastapi import Depends, HTTPException
from schemas.schema import RegisterUserSchema, UserResponse, ProfileResponse
from repositories.users import UserRepository, get_user_repository
from utils.logger import CustomLogger
from utils.utils import get_hash_password
from auth.token import create_access_token, get_email_from_payload, create_reset_password_token, \
    get_email_from_reset_password_token, create_email_verification_token, get_email_from_verification_token
from repositories.users import UserRepository
from utils.utils import verify_password
import uuid
from utils.exceptions import GenerateUsernameException, TokenExpiredException

logger = CustomLogger(
            name=__name__,
            log_file='logs/app_logs.log',
        )


class UserService:
    """service class responsible for managing user-related operations"""
    def __init__(self, repository: UserRepository = Depends(get_user_repository) ):
        self.repository = repository


    def create(self, user: RegisterUserSchema) -> UserResponse | None:
        """ this method returns a new user  """
        existing_user = self.repository.get_by_email(user.email) or self.repository.get_by_username(user.username)
        if existing_user:
            return None
        hashed_password = get_hash_password(user.password)
        user_dict = user.model_dump(exclude={"password"})
        user_dict["hashed_password"] = hashed_password
        new_user = self.repository.create(user_dict)
        if new_user:
            return UserResponse(
                id=new_user.id,
                username=new_user.username,
                email=new_user.email,
                is_active=new_user.is_active,
                created_at=new_user.local_date().strftime('%Y-%m-%d, %H:%M')
            )

        return None


    def get_by_id(self, user_id:int) -> UserResponse | None:
        """this method returns user by id"""
        user = self.repository.get_by_id(user_id)
        if user:
            return UserResponse.model_validate(UserResponse.local_time(user))
        return None


    def get_by_email(self, email:str) -> UserResponse | None:
        """this method returns user by id"""
        user = self.repository.get_by_email(email)
        if user:
            return user
        return None


    def get_by_username(self, username:str) -> UserResponse | None:
        """this method returns user by id"""
        user = self.repository.get_by_username(username)
        if user:
            return user
        return None


    def all(self)-> List[UserResponse] | List:
        """this method returns all users in database"""
        users = self.repository.all()
        if users:
            return [UserResponse.model_validate(user) for user in users]
        return []


    def delete(self, user_id:int) -> bool:
        """this method returns all users in database"""
        user = self.get_by_id(user_id)
        if not user:
            return False
        return self.repository.delete(user_id)


    def update(self, user_id: int, data: dict) -> UserResponse | None:
        """this method updates an existing user in the database."""
        user = self.repository.get_by_id(user_id)
        if not user:
            return None
        return self.repository.update(user_id, data)


    def authenticate_user(self, password, current_user):
        """authenticates a user by verifying the password"""
        if not verify_password(password, current_user.hashed_password):
            return False
        access_token = create_access_token(data={"sub": current_user.email})
        return access_token


    def get_user_by_token(self, token:str):
        """returns a user based on a valid JWT token"""
        email = get_email_from_payload(token)
        return self.repository.get_by_email(email=email)


    def profile(self, user_id:int):
        user = self.repository.get_by_id(user_id)
        if user:
            return ProfileResponse.local_time(user)
        return None


    def create_reset_password_token(self, current_user):
        return create_reset_password_token(data={"sub": current_user.email})


    def create_reset_link(self, token):
        return settings.RESET_URL + '?t='+ token


    def reset_password(self, token, new_password):
        email = get_email_from_reset_password_token(token)
        user = self.repository.get_by_email(email)
        if not user:
            return None

        hashed_password = get_hash_password(new_password)
        update_data = {"hashed_password": hashed_password}
        return self.repository.update(user.id, update_data)


    def create_verification_token(self, user):
        return create_email_verification_token(data={"sub": user.email})


    def create_verification_email_link(self, token):
        return settings.EMAIL_VERIFICATION_URL + '?t=' + token


    def verify_email(self, token: str):
        """verifies email"""
        email = get_email_from_verification_token(token)
        user = self.repository.get_by_email(email)
        if not user:
            return None
        return email


    def generate_username(self, max_attempts: int = 3):
        """this method returns a unique usrname of type string"""
        attempts = 0
        while attempts < max_attempts:
            username = str(uuid.uuid4())[:10]
            existing_username = self.get_by_username(username)
            if not existing_username:
                return username
            attempts += 1
        raise GenerateUsernameException()



class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(String, unique=True, default=lambda: str(uuid4()), index=True)


