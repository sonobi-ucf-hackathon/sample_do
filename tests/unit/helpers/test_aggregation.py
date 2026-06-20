from datetime import datetime, timezone

import pytest

from app.helpers.aggregation import aggregate_counts_by_type
from app.schemas.event import EventIn
from app.storage.in_memory_event_store import get_event_store


def test_aggregate_counts_by_type_filters_window() -> None:
    store = get_event_store()
    store.clear()

    events = [
        EventIn(
            type="user.signup",
            timestamp=datetime(2026, 6, 19, 10, 0, 0, tzinfo=timezone.utc),
            payload={"user_id": "u-1"},
        ),
        EventIn(
            type="user.signup",
            timestamp=datetime(2026, 6, 19, 10, 5, 0, tzinfo=timezone.utc),
            payload={"user_id": "u-2"},
        ),
        EventIn(
            type="order.created",
            timestamp=datetime(2026, 6, 19, 10, 7, 0, tzinfo=timezone.utc),
            payload={"order_id": "o-1"},
        ),
    ]

    for event in events:
        store.add_event(event)

    counts = aggregate_counts_by_type(
        start_time=datetime(2026, 6, 19, 10, 0, 0, tzinfo=timezone.utc),
        end_time=datetime(2026, 6, 19, 10, 6, 0, tzinfo=timezone.utc),
        events=store.list_events(),
    )

    assert counts == {"user.signup": 2}


def test_aggregate_counts_by_type_rejects_invalid_range() -> None:
    with pytest.raises(ValueError) as exc_info:
        aggregate_counts_by_type(
            start_time=datetime(2026, 6, 19, 11, 0, 0, tzinfo=timezone.utc),
            end_time=datetime(2026, 6, 19, 10, 0, 0, tzinfo=timezone.utc),
            events=[],
        )

    assert str(exc_info.value) == "start_time must be <= end_time"


def test_aggregate_counts_by_type_returns_empty_for_empty_window() -> None:
    counts = aggregate_counts_by_type(
        start_time=datetime(2026, 6, 19, 10, 0, 0, tzinfo=timezone.utc),
        end_time=datetime(2026, 6, 19, 10, 5, 0, tzinfo=timezone.utc),
        events=[],
    )

    assert counts == {}
