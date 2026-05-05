import jwt
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from auth.token import create_access_token, decode_access_token
from repositories.users import UserRepository
from schemas.schema import RegisterUserSchema
from services.users import UserService
from utils.exceptions import TokenExpiredException, CredentialsException
from core.config import settings


def test_create_user(session: Session):
    user_data = {
        "username": "testuser58",
        "email": "super-puper58@example.com",
        "firstname": "Test",
        "lastname": "User",
        "password": "T123456789t",
        "password_check": "T123456789t",
        "is_active": True
    }
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**user_data))
    assert created_user is not None
    retrieved_user = repo.get_by_email(user_data["email"])
    assert retrieved_user.hashed_password != user_data["password"]
    the_same_user = service.create(RegisterUserSchema(**user_data))
    assert the_same_user is None


def test_get_user_by_id(session: Session):
    user_data = {
        "username": "testuser59",
        "email": "super-puper59@example.com",
        "firstname": "Test",
        "lastname": "User",
        "password": "T123456789t",
        "is_active": True
    }
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**user_data))
    retrieved_user = repo.get_by_id(created_user.id)
    assert retrieved_user.id == created_user.id
    non_existent_user = repo.get_by_id(77777771)
    assert non_existent_user is None



def test_get_user_by_email(session: Session):
    user_data = {
        "username": "testuser60",
        "email": "super-puper60@example.com",
        "firstname": "Test",
        "lastname": "User",
        "password": "T123456789t",
        "is_active": True
    }
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**user_data))
    retrieved_user = repo.get_by_email(created_user.email)
    assert retrieved_user.email == created_user.email
    non_existent_user = repo.get_by_email("nonexistent@example.com")
    assert non_existent_user is None


def test_all_users(session: Session):
    user_data1 = {
        "username": "testuser61",
        "email": "super-puper61@example.com",
        "firstname": "Test",
        "lastname": "User",
        "password": "T123456789t",
        "is_active": True
    }
    user_data2 = {
        "username": "testuser62",
        "email": "super-puper62@example.com",
        "firstname": "Test",
        "lastname": "User",
        "password": "T123456789t",
        "is_active": True
    }
    repo = UserRepository(session)
    service = UserService(repo)
    service.create(RegisterUserSchema(**user_data1))
    service.create(RegisterUserSchema(**user_data2))
    all_users = repo.all()
    assert isinstance(all_users, list)
    assert len(all_users)==2


def test_delete_user(session: Session):
    user_data = {
        "username": "testuser58",
        "email": "super-puper58@example.com",
        "firstname": "Test",
        "lastname": "User",
        "password": "T123456789t",
        "is_active": True
    }
    repo = UserRepository(session)
    service = UserService(repo)
    created_user = service.create(RegisterUserSchema(**user_data))
    deletion_success = repo.delete(created_user.id)
    assert deletion_success is True
    deletion_nonexistent = service.delete(1111111)
    assert deletion_nonexistent is False


def test_create_access_token():
    data = {"sub": "testuser54@example.com"}
    token = create_access_token(data)
    assert token is not None
    decoded_data = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert decoded_data["sub"] == "testuser54@example.com"



def test_verify_token_expired():
    expired_time = datetime.utcnow() - timedelta(minutes=1)
    token = jwt.encode(
        {"sub": "testuser@example.com", "exp": expired_time},
        settings.JWT_SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    try:
        decode_access_token(token)
    except TokenExpiredException as e:
        assert "token has expired" in str(e).lower()


def test_verify_token_invalid():
    invalid_token = "invalid.token.here"
    try:
        decode_access_token(invalid_token)
    except CredentialsException as e:
        assert "invalid token" in str(e).lower()

