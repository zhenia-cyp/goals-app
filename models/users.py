from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import MetaData, DateTime
import datetime
from sqlalchemy.sql import func
from db.database import Base
from pytz import timezone

metadata = MetaData()


class User(Base):
    """Represents a user in the system with authentication details"""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column(unique=True)
    firstname: Mapped[str]
    lastname: Mapped[str]
    hashed_password: Mapped[str]
    is_active: Mapped[bool] = mapped_column(default=False)
    is_superuser: Mapped[bool] = mapped_column(default=False)
    role: Mapped[str | None] = mapped_column(nullable=True)
    google_access_token: Mapped[str | None] = mapped_column(nullable=True, default=None)
    google_refresh_token: Mapped[str | None] = mapped_column(nullable=True, default=None)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=True, server_default=func.now()
    )
    def local_date(self, local_tz='Europe/Kyiv'):
        local_timezone = timezone(local_tz)
        self.created_at = self.created_at.astimezone(local_timezone)
        return self.created_at

    def __str__(self) -> str:
        return f"User(id={self.id}, username='{self.username}', email='{self.email}', " \
               f"role='{self.role}', created_at={self.created_at}"


    def __repr__(self) -> str:
        return f"User(id={self.id}, username='{self.username}', email='{self.email}', " \
               f"role='{self.role}', created_at={self.created_at}"












