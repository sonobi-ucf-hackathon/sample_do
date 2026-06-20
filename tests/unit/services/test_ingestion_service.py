from datetime import datetime, timezone

import pytest

from app.models.event_record import EventRecord
from app.schemas.event import EventIn
from app.services.ingestion_service import EventIngestionService


class _FakeStore:
    def __init__(self) -> None:
        self.last_event: EventIn | None = None

    def add_event(self, event: EventIn) -> EventRecord:
        self.last_event = event
        return EventRecord(
            id="evt-1",
            type=event.type,
            timestamp=event.timestamp,
            payload=event.payload,
            ingested_at=datetime(2026, 6, 20, 0, 0, 0, tzinfo=timezone.utc),
        )

    def list_events(self) -> list[EventRecord]:
        return []

    def clear(self) -> None:
        return None


def test_ingest_delegates_to_store_and_returns_record() -> None:
    store = _FakeStore()
    service = EventIngestionService(store=store)
    event = EventIn(
        type="user.signup",
        timestamp=datetime(2026, 6, 20, 10, 0, 0, tzinfo=timezone.utc),
        payload={"user_id": "u-1"},
    )

    record = service.ingest(event)

    assert store.last_event == event
    assert record.id == "evt-1"
    assert record.type == "user.signup"


def test_ingest_propagates_store_error() -> None:
    class _FailingStore(_FakeStore):
        def add_event(self, event: EventIn) -> EventRecord:
            raise RuntimeError("store write failed")

    service = EventIngestionService(store=_FailingStore())
    event = EventIn(
        type="user.signup",
        timestamp=datetime(2026, 6, 20, 10, 0, 0, tzinfo=timezone.utc),
        payload={"user_id": "u-1"},
    )

    with pytest.raises(RuntimeError, match="store write failed"):
        service.ingest(event)
