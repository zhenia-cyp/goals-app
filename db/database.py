from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import Session
from core.config import settings
from sqlalchemy.ext.declarative import declarative_base



engine = create_engine(settings.DATABASE_URL)


session_maker = sessionmaker(bind=engine)

def get_session() -> Session:
    with session_maker() as session:
        yield session

Base = declarative_base()
Base.metadata.create_all(bind=engine)