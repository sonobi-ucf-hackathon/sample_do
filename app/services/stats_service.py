from datetime import datetime

from app.helpers.aggregation import aggregate_counts_by_type
from app.storage.store import EventStore


class EventStatsService:
    def __init__(self, store: EventStore) -> None:
        self._store = store

    def counts_by_type(self, start_time: datetime, end_time: datetime) -> dict[str, int]:
        events = self._store.list_events()
        return aggregate_counts_by_type(start_time=start_time, end_time=end_time, events=events)
