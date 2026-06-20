from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.main import app
from app.storage.in_memory_event_store import get_event_store


def test_get_stats_returns_counts_by_type() -> None:
    store = get_event_store()
    store.clear()

    client = TestClient(app)
    base_events = [
        {
            "type": "user.signup",
            "timestamp": datetime(2026, 6, 19, 10, 0, 0, tzinfo=timezone.utc).isoformat(),
            "payload": {"user_id": "u-1"},
        },
        {
            "type": "order.created",
            "timestamp": datetime(2026, 6, 19, 10, 3, 0, tzinfo=timezone.utc).isoformat(),
            "payload": {"order_id": "o-1"},
        },
        {
            "type": "user.signup",
            "timestamp": datetime(2026, 6, 19, 10, 4, 0, tzinfo=timezone.utc).isoformat(),
            "payload": {"user_id": "u-2"},
        },
    ]

    for event in base_events:
        client.post("/events", json=event)

    response = client.get(
        "/stats",
        params={
            "start_time": datetime(2026, 6, 19, 10, 0, 0, tzinfo=timezone.utc).isoformat(),
            "end_time": datetime(2026, 6, 19, 10, 5, 0, tzinfo=timezone.utc).isoformat(),
        },
    )

    assert response.status_code == 200
    assert response.json()["counts"] == {"order.created": 1, "user.signup": 2}


def test_get_stats_rejects_invalid_range() -> None:
    client = TestClient(app)
    response = client.get(
        "/stats",
        params={
            "start_time": datetime(2026, 6, 19, 11, 0, 0, tzinfo=timezone.utc).isoformat(),
            "end_time": datetime(2026, 6, 19, 10, 0, 0, tzinfo=timezone.utc).isoformat(),
        },
    )

    assert response.status_code == 400
    body = response.json()
    assert body["error"]["code"] == "HTTP_ERROR"
