from datetime import datetime

from fastapi import APIRouter, HTTPException, Query

from app.dependencies import EventIngestionServiceDep, EventStatsServiceDep
from app.schemas.event import EventIn, EventIngestResponse, EventStatsResponse, HealthResponse

router = APIRouter(tags=["events"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(status="ok")


@router.post("/events", response_model=EventIngestResponse, status_code=201)
def ingest_event(
    event: EventIn,
    ingestion_service: EventIngestionServiceDep,
) -> EventIngestResponse:
    record = ingestion_service.ingest(event)
    return EventIngestResponse(event_id=record.id, status="accepted")


@router.get("/stats", response_model=EventStatsResponse)
def get_stats(
    stats_service: EventStatsServiceDep,
    start_time: datetime = Query(..., description="Start of query window (ISO-8601)."),
    end_time: datetime = Query(..., description="End of query window (ISO-8601)."),
) -> EventStatsResponse:
    try:
        counts = stats_service.counts_by_type(start_time=start_time, end_time=end_time)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return EventStatsResponse(start_time=start_time, end_time=end_time, counts=counts)
