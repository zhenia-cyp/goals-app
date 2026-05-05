from pydantic import BaseModel, ConfigDict
from typing import List
from pydantic import BaseModel
from enum import Enum
from datetime import date, time


class StepStatus(str, Enum):
    todo = "todo"
    active = "in progress"
    done = "done"


class StepUpdateStatus(BaseModel):
    status: StepStatus


class GoalBase(BaseModel):
    text: str

    model_config = ConfigDict(from_attributes=True)


class StepBase(BaseModel):
    text: str

    model_config = ConfigDict(from_attributes=True)


class StepResponse(BaseModel):
    id: int
    text: str
    status: StepStatus
    start_date: date | None = None
    start_time: time | None = None
    days_per_week: int | None = None

    model_config = ConfigDict(from_attributes=True)


class GoalResponse(GoalBase):
    id: int
    steps: List[str]

    model_config = ConfigDict(from_attributes=True)


class GoalStepsResponse(BaseModel):
    id: int
    text: str
    steps: List[StepResponse]

    model_config = ConfigDict(from_attributes=True)