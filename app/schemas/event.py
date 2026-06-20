from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EventIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: str = Field(..., min_length=1, max_length=100)
    timestamp: datetime
    payload: dict[str, Any]

    @field_validator("type")
    @classmethod
    def normalize_type(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("type must not be blank")
        return normalized


class EventIngestResponse(BaseModel):
    event_id: str
    status: str


class EventStatsResponse(BaseModel):
    start_time: datetime
    end_time: datetime
    counts: dict[str, int]


class HealthResponse(BaseModel):
    status: str
