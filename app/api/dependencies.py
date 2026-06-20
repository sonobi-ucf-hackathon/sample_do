from typing import Annotated

from fastapi import Depends

from app.services.event_store import InMemoryEventStore, get_event_store
from app.services.stats_service import EventStatsService

EventStoreDep = Annotated[InMemoryEventStore, Depends(get_event_store)]


def get_event_stats_service(store: EventStoreDep) -> EventStatsService:
	return EventStatsService(store=store)


EventStatsServiceDep = Annotated[EventStatsService, Depends(get_event_stats_service)]
