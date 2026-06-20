from collections import Counter
from datetime import datetime
from typing import Iterable

from app.models.event_record import EventRecord


def aggregate_counts_by_type(
    start_time: datetime, end_time: datetime, events: Iterable[EventRecord]
) -> dict[str, int]:
    if start_time > end_time:
        raise ValueError("start_time must be <= end_time")

    counter: Counter[str] = Counter()

    for event in events:
        if start_time <= event.timestamp <= end_time:
            counter[event.type] += 1

    return dict(sorted(counter.items(), key=lambda item: item[0]))
