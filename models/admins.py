from sqlalchemy import String, Integer, event
from sqlalchemy.orm import mapped_column, Mapped
from db.database import Base
from utils.utils import pwd_context


class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String, nullable=False)


