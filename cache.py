from fastapi import FastAPI

from mock_data import EVENTS_BY_ROOM, ROOMS, BUILDINGS

from os import getenv

import asyncio
import logging
from contextlib import asynccontextmanager
from copy import deepcopy
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def load_inventory():
    return {
        "rooms": deepcopy(ROOMS),
        "buildings": deepcopy(BUILDINGS),
    }


def load_events():
    return deepcopy(EVENTS_BY_ROOM)


async def refresh_cache(app: FastAPI, key: str, loader, ttl_seconds: int):
    while True:
        await asyncio.sleep(ttl_seconds)

        try:
            fresh_data = await asyncio.to_thread(loader)
        except Exception:
            logger.exception("Impossible de rafraîchir le cache %s", key)
        else:
            setattr(app.state, key, fresh_data)
            app.state.last_sync = datetime.now(timezone.utc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    inventory_ttl = int(getenv("INVENTORY_CACHE_TTL_SECONDS", "3600"))
    events_ttl = int(getenv("EVENTS_CACHE_TTL_SECONDS", "60"))

    if inventory_ttl <= 0 or events_ttl <= 0:
        raise ValueError("Cache TTLs must be positive.")

    app.state.inventory = load_inventory()
    app.state.events_by_room = load_events()
    app.state.last_sync = datetime.now(timezone.utc)

    tasks = [
        asyncio.create_task(
            refresh_cache(app, "inventory", load_inventory, inventory_ttl)
        ),
        asyncio.create_task(
            refresh_cache(app, "events_by_room", load_events, events_ttl)
        ),
    ]

    try:
        yield
    finally:
        for task in tasks:
            task.cancel()

        await asyncio.gather(*tasks, return_exceptions=True)
