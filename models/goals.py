from sqlalchemy import DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship, declarative_base, DeclarativeBase
import datetime
from models.users import Base
from sqlalchemy.sql import func


class Goal(Base):
    """Represents a goal associated with a user."""
    __tablename__ = "goals"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    text: Mapped[str] = mapped_column(Text, nullable=False)
    start_day: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    time_zone: Mapped[str] = mapped_column(nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    steps = relationship("Step", back_populates="goal", order_by="Step.id", cascade="all, delete-orphan", lazy="select")


    def __str__(self) -> str:
        return f"Goal(id={self.id}, user_id={self.user_id}, text='{self.text}', created_at={self.created_at})"

    def __repr__(self) -> str:
        return f"Goal(id={self.id}, user_id={self.user_id}, text='{self.text}', created_at={self.created_at})"