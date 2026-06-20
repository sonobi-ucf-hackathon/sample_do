from app.models.event_record import EventRecord
from app.schemas.event import EventIn
from app.storage.store import EventStore


class EventIngestionService:
    def __init__(self, store: EventStore) -> None:
        self._store = store

    def ingest(self, event: EventIn) -> EventRecord:
        return self._store.add_event(event)
