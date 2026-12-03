import asyncio
import unittest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, Mock, patch

from fastapi import FastAPI

from cache import load_events, refresh_cache


class CacheTests(unittest.IsolatedAsyncioTestCase):
    async def test_refresh_failure_keeps_last_successful_data(self):
        app = FastAPI()
        previous_events = load_events()
        previous_sync = datetime.now(timezone.utc)
        app.state.events_by_room = previous_events
        app.state.last_sync = previous_sync

        failing_loader = Mock(side_effect=RuntimeError("Panne simulée des événements"))
        fake_sleep = AsyncMock(side_effect=[None, asyncio.CancelledError()])

        with patch("cache.asyncio.sleep", fake_sleep):
            with self.assertLogs("cache", level="ERROR"):
                with self.assertRaises(asyncio.CancelledError):
                    await refresh_cache(app, "events_by_room", failing_loader, 60)

        failing_loader.assert_called_once_with()
        self.assertIs(app.state.events_by_room, previous_events)
        self.assertEqual(app.state.last_sync, previous_sync)

    async def test_refresh_success_replaces_cached_data(self):
        app = FastAPI()
        previous_sync = datetime(2025, 1, 23, tzinfo=timezone.utc)
        app.state.events_by_room = {"A101": []}
        app.state.last_sync = previous_sync

        fresh_events = {"B100": []}
        loader = Mock(return_value=fresh_events)
        fake_sleep = AsyncMock(side_effect=[None, asyncio.CancelledError()])

        with patch("cache.asyncio.sleep", fake_sleep):
            with self.assertRaises(asyncio.CancelledError):
                await refresh_cache(app, "events_by_room", loader, 60)

        loader.assert_called_once_with()
        self.assertEqual(app.state.events_by_room, fresh_events)
        self.assertGreater(app.state.last_sync, previous_sync)
