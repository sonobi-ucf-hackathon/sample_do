from typing import Annotated

from fastapi import Depends

from app.storage.in_memory_event_store import get_event_store
from app.storage.store import EventStore
from app.services.ingestion_service import EventIngestionService
from app.services.stats_service import EventStatsService

EventStoreDep = Annotated[EventStore, Depends(get_event_store)]


def get_event_ingestion_service(store: EventStoreDep) -> EventIngestionService:
    return EventIngestionService(store=store)


def get_event_stats_service(store: EventStoreDep) -> EventStatsService:
    return EventStatsService(store=store)


EventIngestionServiceDep = Annotated[
    EventIngestionService, Depends(get_event_ingestion_service)
]
EventStatsServiceDep = Annotated[EventStatsService, Depends(get_event_stats_service)]
