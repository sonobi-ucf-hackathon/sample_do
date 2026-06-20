from datetime import datetime, timezone

import pytest

from app.models.event_record import EventRecord
from app.services.stats_service import EventStatsService


class _FakeStore:
    def __init__(self, events: list[EventRecord]) -> None:
        self._events = events

    def add_event(self, event) -> EventRecord:  # pragma: no cover - not used in these tests
        raise NotImplementedError()

    def list_events(self) -> list[EventRecord]:
        return list(self._events)

    def clear(self) -> None:  # pragma: no cover - not used in these tests
        self._events.clear()


def test_counts_by_type_aggregates_events_from_store() -> None:
    events = [
        EventRecord(
            id="1",
            type="user.signup",
            timestamp=datetime(2026, 6, 20, 10, 0, 0, tzinfo=timezone.utc),
            payload={"user_id": "u-1"},
            ingested_at=datetime(2026, 6, 20, 10, 0, 1, tzinfo=timezone.utc),
        ),
        EventRecord(
            id="2",
            type="order.created",
            timestamp=datetime(2026, 6, 20, 10, 2, 0, tzinfo=timezone.utc),
            payload={"order_id": "o-1"},
            ingested_at=datetime(2026, 6, 20, 10, 2, 1, tzinfo=timezone.utc),
        ),
        EventRecord(
            id="3",
            type="user.signup",
            timestamp=datetime(2026, 6, 20, 10, 3, 0, tzinfo=timezone.utc),
            payload={"user_id": "u-2"},
            ingested_at=datetime(2026, 6, 20, 10, 3, 1, tzinfo=timezone.utc),
        ),
    ]
    service = EventStatsService(store=_FakeStore(events))

    counts = service.counts_by_type(
        start_time=datetime(2026, 6, 20, 10, 0, 0, tzinfo=timezone.utc),
        end_time=datetime(2026, 6, 20, 10, 5, 0, tzinfo=timezone.utc),
    )

    assert counts == {"order.created": 1, "user.signup": 2}


def test_counts_by_type_propagates_invalid_window_error() -> None:
    service = EventStatsService(store=_FakeStore([]))

    with pytest.raises(ValueError) as exc_info:
        service.counts_by_type(
            start_time=datetime(2026, 6, 20, 11, 0, 0, tzinfo=timezone.utc),
            end_time=datetime(2026, 6, 20, 10, 0, 0, tzinfo=timezone.utc),
        )

    assert str(exc_info.value) == "start_time must be <= end_time"
