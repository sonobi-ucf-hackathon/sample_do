from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.main import app
from app.storage.in_memory_event_store import get_event_store


def test_get_health_returns_ok_status() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_health_includes_generated_request_id_header() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.headers.get("X-Request-ID")


def test_get_health_propagates_request_id_header() -> None:
    client = TestClient(app)

    response = client.get("/health", headers={"X-Request-ID": "req-123"})

    assert response.status_code == 200
    assert response.headers.get("X-Request-ID") == "req-123"


def test_post_events_accepts_valid_payload() -> None:
    get_event_store().clear()
    client = TestClient(app)

    response = client.post(
        "/events",
        json={
            "type": "user.signup",
            "timestamp": datetime(2026, 6, 19, 10, 0, 0, tzinfo=timezone.utc).isoformat(),
            "payload": {"user_id": "u-1"},
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "accepted"
    assert isinstance(body["event_id"], str)


def test_post_events_rejects_invalid_payload() -> None:
    client = TestClient(app)

    response = client.post(
        "/events",
        json={
            "type": "",
            "timestamp": "not-a-date",
            "payload": [],
        },
    )

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
