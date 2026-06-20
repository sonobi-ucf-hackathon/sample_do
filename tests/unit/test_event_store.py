from datetime import datetime, timezone

from app.schemas.event import EventIn
from app.services.event_store import InMemoryEventStore


def test_add_event_returns_record() -> None:
    store = InMemoryEventStore()
    payload = {"user_id": "u-1", "source": "web"}

    event = EventIn(
        type="user.signup",
        timestamp=datetime(2026, 6, 19, 10, 0, 0, tzinfo=timezone.utc),
        payload=payload,
    )

    record = store.add_event(event)

    assert record.id
    assert record.type == "user.signup"
    assert record.payload == payload
    assert record.timestamp == event.timestamp


def test_list_events_returns_copy() -> None:
    store = InMemoryEventStore()
    event = EventIn(
        type="order.created",
        timestamp=datetime(2026, 6, 19, 10, 1, 0, tzinfo=timezone.utc),
        payload={"order_id": "o-1"},
    )

    store.add_event(event)
    events = store.list_events()
    events.clear()

    assert len(store.list_events()) == 1
