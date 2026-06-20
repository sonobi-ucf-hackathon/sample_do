from datetime import datetime

from app.services.aggregation import aggregate_counts_by_type
from app.services.event_store import InMemoryEventStore


class EventStatsService:
    def __init__(self, store: InMemoryEventStore) -> None:
        self._store = store

    def counts_by_type(self, start_time: datetime, end_time: datetime) -> dict[str, int]:
        events = self._store.list_events()
        return aggregate_counts_by_type(start_time=start_time, end_time=end_time, events=events)
