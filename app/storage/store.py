from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.event_record import EventRecord
from app.schemas.event import EventIn


class EventStore(ABC):
    @abstractmethod
    def add_event(self, event: EventIn) -> EventRecord:
        pass

    @abstractmethod
    def list_events(self) -> list[EventRecord]:
        pass

    @abstractmethod
    def clear(self) -> None:
        pass
