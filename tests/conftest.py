import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(autouse=True)
def clear_event_store() -> None:
    from app.storage.in_memory_event_store import get_event_store

    store = get_event_store()
    store.clear()
    yield
    store.clear()
