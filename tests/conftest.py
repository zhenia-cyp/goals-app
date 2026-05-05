import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
import psycopg2
from psycopg2 import sql
from core.config import settings
from db.database import Base
from httpx import AsyncClient
from main import app

def create_database():

    conn = psycopg2.connect(
        dbname=settings.POSTGRES_DB,
        user=settings.POSTGRES_USER,
        password=settings.POSTGRES_PASSWORD,
        host=settings.POSTGRES_HOST,
        port=settings.POSTGRES_PORT
    )

    conn.autocommit = True
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'test_db'")
    exists = cursor.fetchone()
    if not exists:
        cursor.execute(sql.SQL("CREATE DATABASE test_db"))
    cursor.close()
    conn.close()

create_database()

engine = create_engine(
    f"postgresql+psycopg2://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@"
    f"{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/test_db"
)
session_maker = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)


@pytest.fixture(scope="function", autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


@pytest.fixture
def session() -> Session:
    with session_maker() as session:
        yield session


# Асинхронні фікстури для FastAPI тестів
@pytest.fixture
async def async_client() -> AsyncClient:
    """Асинхронний HTTP клієнт для тестування FastAPI endpoints"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
async def test_user_data():
    """Тестові дані користувача"""
    return {
        "username": "testuser_async",
        "email": "test_async@example.com",
        "firstname": "Test",
        "lastname": "User",
        "password": "T123456789t",
        "is_active": True
    }
