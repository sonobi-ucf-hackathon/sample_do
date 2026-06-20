from app.dependencies import get_event_ingestion_service, get_event_stats_service
from app.services.ingestion_service import EventIngestionService
from app.services.stats_service import EventStatsService


class _FakeStore:
    def add_event(self, event):
        raise NotImplementedError()

    def list_events(self):
        return []

    def clear(self):
        return None


def test_get_event_ingestion_service_returns_ingestion_service() -> None:
    service = get_event_ingestion_service(_FakeStore())

    assert isinstance(service, EventIngestionService)


def test_get_event_stats_service_returns_stats_service() -> None:
    service = get_event_stats_service(_FakeStore())

    assert isinstance(service, EventStatsService)
