from datetime import time
from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.users import Base



class Schedule(Base):
    __tablename__ = "step_schedules"

    id: Mapped[int] = mapped_column(primary_key=True)
    step_id: Mapped[int] = mapped_column(ForeignKey("steps.id", ondelete="CASCADE"))
    day_of_week: Mapped[str] = mapped_column(nullable=False)
    from_time: Mapped[time] = mapped_column(nullable=False)
    to_time: Mapped[time] = mapped_column(nullable=False)
    step = relationship("Step", back_populates="schedules")

