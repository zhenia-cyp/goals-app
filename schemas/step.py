from pydantic import BaseModel, Field
from enum import Enum
from datetime import date, time, datetime
from typing import List, Dict


class StepStatus(str, Enum):
    todo = "todo"
    active = "in progress"
    done = "done"


class StepUpdateStatus(BaseModel):
    status: StepStatus


class StepSchedule(BaseModel):
    step_id: int
    date: date
    time: time
    days_per_week: int


class GetGoalSchema(BaseModel):
    goal: str


class GetDaySchema(BaseModel):
    day: datetime


class SelectedDays(BaseModel):
    days: List[str]


class DaySchedule(BaseModel):
    from_time: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    to_time: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")



class ScheduleData(BaseModel):
    schedule: Dict[str, DaySchedule]


class CalendarData(BaseModel):
    goal: str
    day: date
    days: List[str]
    schedule: Dict[str, DaySchedule]
    timezone: str


class GCalDateTime(BaseModel):
    dateTime: str
    timeZone: str


class GoogleCalendarEvent(BaseModel):
    summary: str
    description: str
    start: GCalDateTime
    end: GCalDateTime


class EventsResponse(BaseModel):
    events: List[GoogleCalendarEvent]


class StepExportRequest(BaseModel):
    step_ids: List[int]