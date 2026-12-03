from datetime import date, datetime

from pydantic import BaseModel
from typing import Literal


class HealthResponse(BaseModel):
    status: str
    version: str
    google_admin_api_connected: bool
    google_calendar_api_connected: bool
    last_sync: datetime
    response_time_ms: int


class BuildingResponse(BaseModel):
    id: str
    name: str
    address: str
    floors: list[str]


class BuildingsResponse(BaseModel):
    timestamp: datetime
    buildings: list[BuildingResponse]


class BuildingReference(BaseModel):
    id: str
    name: str


class EventResponse(BaseModel):
    title: str
    start: datetime
    end: datetime
    organizer: str


class RoomInfo(BaseModel):
    code: str
    name: str
    capacity: int
    type: str
    status: Literal["available", "occupied", "upcoming", "maintenance"]
    current_event: EventResponse | None
    next_event: EventResponse | None


class RoomResponse(RoomInfo):
    building: BuildingReference
    floor: str


class RoomDetail(RoomInfo):
    schedule_today: list[EventResponse]


class RoomDetailResponse(BaseModel):
    timestamp: datetime
    room: RoomDetail


class SchedulePeriod(BaseModel):
    start: date
    end: date


class RoomScheduleResponse(BaseModel):
    room_code: str
    period: SchedulePeriod
    events: list[EventResponse]


class RoomsResponse(BaseModel):
    timestamp: datetime
    filters: dict[str, str | int]
    count: int
    rooms: list[RoomResponse]


class ErrorDetail(BaseModel):
    code: str
    message: str
    timestamp: datetime


class ErrorResponse(BaseModel):
    error: ErrorDetail
