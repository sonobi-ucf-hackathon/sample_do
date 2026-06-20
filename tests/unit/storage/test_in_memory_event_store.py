from datetime import datetime, timezone

from app.schemas.event import EventIn
from app.storage.in_memory_event_store import InMemoryEventStore, get_event_store
from app.storage.store import EventStore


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


def test_in_memory_store_implements_event_store_contract() -> None:
    store = InMemoryEventStore()

    assert isinstance(store, EventStore)


def test_get_event_store_returns_singleton_instance() -> None:
    store_a = get_event_store()
    store_b = get_event_store()

    assert store_a is store_b
