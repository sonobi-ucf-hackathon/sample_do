from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class EventRecord:
    id: str
    type: str
    timestamp: datetime
    payload: dict[str, Any]
    ingested_at: datetime
