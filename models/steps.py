import datetime
from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.users import Base
from schemas.step import StepStatus



class Step(Base):
    __tablename__ = "steps"

    id: Mapped[int] = mapped_column(primary_key=True)
    goal_id: Mapped[int] = mapped_column(ForeignKey("goals.id", ondelete="CASCADE"))
    text: Mapped[str] = mapped_column(Text, nullable=False)
    goal = relationship("Goal", back_populates="steps")
    status: Mapped[str] = mapped_column(
        nullable=False, default=StepStatus.todo
    )
    schedules = relationship("Schedule", back_populates="step", cascade="all, delete-orphan", lazy="select")

    def __str__(self) -> str:
        return f"Step (id={self.id},text='{self.text},status={self.status}'"

    def __repr__(self) -> str:
        return f"Step (id={self.id},text='{self.text}, status={self.status}'"