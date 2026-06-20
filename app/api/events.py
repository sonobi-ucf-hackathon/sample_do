from datetime import datetime

from fastapi import APIRouter, Query

from app.api.dependencies import EventStatsServiceDep, EventStoreDep
from app.schemas.event import EventIn, EventIngestResponse, EventStatsResponse

router = APIRouter(tags=["events"])


@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/events", response_model=EventIngestResponse, status_code=201)
def ingest_event(
    event: EventIn,
    store: EventStoreDep,
) -> EventIngestResponse:
    record = store.add_event(event)
    return EventIngestResponse(event_id=record.id, status="accepted")


@router.get("/stats", response_model=EventStatsResponse)
def get_stats(
    stats_service: EventStatsServiceDep,
    start_time: datetime = Query(..., description="Start of query window (ISO-8601)."),
    end_time: datetime = Query(..., description="End of query window (ISO-8601)."),
) -> EventStatsResponse:
    counts = stats_service.counts_by_type(start_time=start_time, end_time=end_time)
    return EventStatsResponse(start_time=start_time, end_time=end_time, counts=counts)
