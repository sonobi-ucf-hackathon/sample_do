from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.schemas.event import EventIn


def test_event_in_normalizes_type_whitespace() -> None:
    event = EventIn(
        type="  user.signup  ",
        timestamp=datetime(2026, 6, 20, 10, 0, 0, tzinfo=timezone.utc),
        payload={"user_id": "u-1"},
    )

    assert event.type == "user.signup"


def test_event_in_rejects_blank_type_after_trim() -> None:
    with pytest.raises(ValidationError):
        EventIn(
            type="   ",
            timestamp=datetime(2026, 6, 20, 10, 0, 0, tzinfo=timezone.utc),
            payload={"user_id": "u-1"},
        )
