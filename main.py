from cache import lifespan
from availability import events_for_period, room_availability
from schemas import (
    BuildingsResponse,
    HealthResponse,
    RoomsResponse,
    RoomDetailResponse,
    RoomScheduleResponse,
    ErrorResponse,
)

from asyncio import events
from datetime import date, datetime, timedelta, timezone
from time import perf_counter
from os import name
from sqlite3.dbapi2 import Timestamp

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from typing import Literal


app = FastAPI(title="Campus Room Status", lifespan=lifespan)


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


@app.get("/api/v1/health", response_model=HealthResponse)
def health():
    started_at = perf_counter()

    result = {
        "status": "healthy",
        "version": "0.1.0",
        "google_admin_api_connected": False,
        "google_calendar_api_connected": False,
        "last_sync": app.state.last_sync.isoformat().replace("+00:00", "Z"),
        "response_time_ms": 0,
    }

    result["response_time_ms"] = round((perf_counter() - started_at) * 1000)
    return result


@app.get(
    "/api/v1/rooms",
    response_model=RoomsResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Paramètres invalides"},
    },
)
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
    rooms = [
        {
            **room,
            **room_availability(app.state.events_by_room.get(room["code"], []), now),
        }
        for room in app.state.inventory["rooms"]
    ]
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


@app.get(
    "/api/v1/rooms/{code}",
    response_model=RoomDetailResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Salle introuvable"},
    },
)
def get_room(code: str):
    now = datetime.now(timezone.utc)
    timestamp = now.isoformat().replace("+00:00", "z")
    today = now.date()
    for room in app.state.inventory["rooms"]:
        if room["code"] == code:
            events = app.state.events_by_room.get(code, [])
            return {
                "timestamp": timestamp,
                "room": {
                    "code": room["code"],
                    "name": room["name"],
                    "capacity": room["capacity"],
                    "type": room["type"],
                    **room_availability(events, now),
                    "schedule_today": events_for_period(events, today, today),
                },
            }

    return room_not_found(code)


@app.get("/api/v1/buildings", response_model=BuildingsResponse)
def list_buildings():
    return {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "buildings": app.state.inventory["buildings"],
    }


@app.get(
    "/api/v1/rooms/{code}/schedule",
    response_model=RoomScheduleResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Paramètres invalides"},
        404: {"model": ErrorResponse, "description": "Salle introuvable"},
    },
)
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

    for room in app.state.inventory["rooms"]:
        if room["code"] == code:
            events = app.state.events_by_room.get(code, [])
            return {
                "room_code": code,
                "period": {"start": start, "end": end},
                "events": events_for_period(events, start, end),
            }

    return room_not_found(code)


generate_openapi = app.openapi


def custom_openapi():
    schema = generate_openapi()

    for path in schema["paths"].values():
        for operation in path.values():
            if isinstance(operation, dict):
                operation.get("responses", {}).pop("422", None)

    return schema


app.openapi = custom_openapi
