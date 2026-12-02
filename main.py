from asyncio import events
from datetime import date, datetime, timedelta, timezone
from os import name
from sqlite3.dbapi2 import Timestamp

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from typing import Literal


app = FastAPI(title="Campus Room Status")


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": "INVALID_PARAMETERS",
                "message": "Un ou plusieurs paramètres sont invalides.",
                "timestamp": datetime.now(timezone.utc)
                .isoformat()
                .replace("+00:00", "Z"),
            }
        },
    )


@app.get("/api/v1/health")
def health() -> dict[str, str]:
    return {"status": "starting", "version": "0.1.0"}


ROOMS = [
    {
        "code": "A101",
        "name": "Salle A101",
        "building": {"id": "BAT-A", "name": "Bâtiment A"},
        "floor": "1",
        "capacity": 24,
        "type": "TP",
        "status": "available",
        "current_event": None,
        "next_event": None,
    },
    {
        "code": "A102",
        "name": "Salle A102",
        "building": {"id": "BAT-A", "name": "Bâtiment A"},
        "floor": "1",
        "capacity": 40,
        "type": "TP",
        "status": "available",
        "current_event": None,
        "next_event": None,
    },
    {
        "code": "B100",
        "name": "Salle B100",
        "building": {"id": "BAT-B", "name": "Bâtiment B"},
        "floor": "1",
        "capacity": 36,
        "type": "TD",
        "status": "available",
        "current_event": None,
        "next_event": None,
    },
]

EVENTS_BY_ROOM = {
    "B100": [
        {
            "title": "TD de Python",
            "start": "2026-12-02T14:51:00Z",
            "end": "2026-12-02T15:30:00Z",
            "organizer": "Équipe pédagogique",
        },
    ],
}


def room_availability(code: str, now: datetime):
    current_event = None
    next_event = None

    events = sorted(EVENTS_BY_ROOM.get(code, []), key=lambda event: event["start"])

    for event in events:
        start = datetime.fromisoformat(event["start"])
        end = datetime.fromisoformat(event["end"])

        if start <= now < end and current_event is None:
            current_event = event
        elif now < start:
            next_event = event
            break
    if current_event is not None:
        status = "occupied"
    elif next_event is not None and (
        datetime.fromisoformat(next_event["start"]) - now < timedelta(minutes=30)
    ):
        status = "upcoming"
    else:
        status = "available"

    return {
        "status": status,
        "current_event": current_event,
        "next_event": next_event,
    }


def events_for_period(code: str, start: date, end: date):
    events = []

    for event in EVENTS_BY_ROOM.get(code, []):
        event_date = datetime.fromisoformat(event["start"]).date()

        if start <= event_date <= end:
            events.append(event)

    return events


@app.get("/api/v1/rooms")
def list_rooms(
    capacity_min: int | None = None,
    capacity_max: int | None = None,
    building: str | None = None,
    type: str | None = None,
    status: Literal["available", "occupied", "upcoming", "maintenance"] | None = None,
    sort: Literal["name", "capacity", "status"] | None = None,
    order: Literal["asc", "desc"] | None = None,
):
    now = datetime.now(timezone.utc)
    rooms = [{**room, **room_availability(room["code"], now)} for room in ROOMS]
    filters = {}

    if capacity_min is not None:
        filters["capacity_min"] = capacity_min
        rooms = [room for room in rooms if room["capacity"] >= capacity_min]

    if capacity_max is not None:
        filters["capacity_max"] = capacity_max
        rooms = [room for room in rooms if room["capacity"] <= capacity_max]

    if building is not None:
        filters["building"] = building
        rooms = [room for room in rooms if room["building"]["id"] == building]

    if type is not None:
        filters["type"] = type
        rooms = [room for room in rooms if room["type"] == type]

    if status is not None:
        filters["status"] = status
        rooms = [room for room in rooms if room["status"] == status]

    if sort is not None:
        rooms.sort(
            key=lambda room: room[sort],
            reverse=order == "desc",
        )

    return {
        "timestamp": now.isoformat().replace("+00:00", "Z"),
        "filters": filters,
        "count": len(rooms),
        "rooms": rooms,
    }


def room_not_found(code: str) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={
            "error": {
                "code": "ROOM_NOT_FOUND",
                "message": f"La salle avec le code '{code}' n'existe pas.",
                "timestamp": datetime.now(timezone.utc)
                .isoformat()
                .replace("+00:00", "Z"),
            }
        },
    )


@app.get("/api/v1/rooms/{code}")
def get_room(code: str):
    now = datetime.now(timezone.utc)
    timestamp = now.isoformat().replace("+00:00", "z")
    today = now.date()
    for room in ROOMS:
        if room["code"] == code:
            return {
                "timestamp": timestamp,
                "room": {
                    "code": room["code"],
                    "name": room["name"],
                    "capacity": room["capacity"],
                    "type": room["type"],
                    **room_availability(code, now),
                    "schedule_today": events_for_period(code, today, today),
                },
            }

    return room_not_found(code)


@app.get("/api/v1/buildings")
def list_buildings():
    return {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "buildings": [
            {
                "id": "BAT-A",
                "name": "Bâtiment A",
                "address": "10 rue de l'Innovation",
                "floors": ["RDC", "1"],
            },
            {
                "id": "BAT-B",
                "name": "Bâtiment B",
                "address": "12 rue de l'Innovation",
                "floors": ["RDC", "1"],
            },
        ],
    }


@app.get("/api/v1/rooms/{code}/schedule")
def get_room_schedule(code: str, start: date, end: date):
    if start > end:
        return JSONResponse(
            status_code=400,
            content={
                "error": {
                    "code": "INVALID_PARAMETERS",
                    "message": "La date de début doit précéder ou égaler la date de fin.",
                    "timestamp": datetime.now(timezone.utc)
                    .isoformat()
                    .replace("+00:00", "Z"),
                }
            },
        )

    for room in ROOMS:
        if room["code"] == code:
            return {
                "room_code": code,
                "period": {"start": start, "end": end},
                "events": events_for_period(code, start, end),
            }

    return room_not_found(code)
