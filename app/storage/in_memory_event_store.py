from __future__ import annotations

from datetime import datetime, timezone
from threading import Lock
from uuid import uuid4

from app.models.event_record import EventRecord
from app.schemas.event import EventIn
from app.storage.store import EventStore


class InMemoryEventStore(EventStore):
    def __init__(self) -> None:
        self._events: list[EventRecord] = []
        self._lock = Lock()

    def add_event(self, event: EventIn) -> EventRecord:
        ingested_at = datetime.now(timezone.utc)
        record = EventRecord(
            id=str(uuid4()),
            type=event.type,
            timestamp=event.timestamp,
            payload=event.payload,
            ingested_at=ingested_at,
        )
        with self._lock:
            self._events.append(record)
        return record

    def list_events(self) -> list[EventRecord]:
        with self._lock:
            return list(self._events)

    def clear(self) -> None:
        with self._lock:
            self._events.clear()


_STORE = InMemoryEventStore()


def get_event_store() -> EventStore:
    return _STORE
