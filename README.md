# FastAPI Event Ingestion Service

Production-minded event ingestion API with in-memory storage, dependency-injected services, and stats aggregation by type/time range.

## What It Does

- Ingest events via `POST /events`
- Query aggregated counts via `GET /stats`
- Expose a health endpoint for DigitalOcean App Platform
- Propagate request correlation via `X-Request-ID`
- Keep route logic thin and move behavior into services

## Architecture

- [app/api/handlers.py](app/api/handlers.py) contains the HTTP routes.
- [app/dependencies.py](app/dependencies.py) contains FastAPI wiring.
- [app/services/ingestion_service.py](app/services/ingestion_service.py) handles event ingestion.
- [app/services/stats_service.py](app/services/stats_service.py) handles stats queries.
- [app/helpers/aggregation.py](app/helpers/aggregation.py) is a pure aggregation helper.
- [app/storage/store.py](app/storage/store.py) defines the storage abstraction.
- [app/storage/in_memory_event_store.py](app/storage/in_memory_event_store.py) is the in-memory, thread-safe store.
- [app/core/middleware.py](app/core/middleware.py) adds request context middleware for request ID propagation.
- [app/core/request_context.py](app/core/request_context.py) stores per-request correlation context for logs.
- [app/helpers](app/helpers) and [app/utils](app/utils) are reserved for non-domain helper/utility code so services stay domain-focused.

## Source/Test Layout

The test tree mirrors the application tree so each logic-bearing source module has a matching unit test module.

- [tests/unit/dependencies/test_dependencies.py](tests/unit/dependencies/test_dependencies.py) covers `app/dependencies.py`
- [tests/unit/helpers/test_aggregation.py](tests/unit/helpers/test_aggregation.py) covers `app/helpers/aggregation.py`
- [tests/unit/schemas/test_event.py](tests/unit/schemas/test_event.py) covers `app/schemas/event.py`
- [tests/unit/services/test_ingestion_service.py](tests/unit/services/test_ingestion_service.py) covers `app/services/ingestion_service.py`
- [tests/unit/services/test_stats_service.py](tests/unit/services/test_stats_service.py) covers `app/services/stats_service.py`
- [tests/unit/storage/test_in_memory_event_store.py](tests/unit/storage/test_in_memory_event_store.py) covers `app/storage/in_memory_event_store.py`

## Event Model

Each event includes:

- `type` (string)
- `timestamp` (ISO-8601 datetime)
- `payload` (arbitrary JSON object)

## Quick Start

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

2. Run locally:

```bash
./scripts/run_dev.sh
```

3. Smoke test:

```bash
./scripts/smoke_test.sh
```

## API

### `POST /events`

Request body example:

```json
{
  "type": "user.signup",
  "timestamp": "2026-06-19T10:00:00Z",
  "payload": {
    "user_id": "u-1",
    "source": "web"
  }
}
```

Successful response:

```json
{
  "event_id": "f6ea7eab-7d35-4d62-b056-a7176b21fa7d",
  "status": "accepted"
}
```

### `GET /stats`

Query params:

- `start_time`: ISO-8601 datetime
- `end_time`: ISO-8601 datetime

Example:

```text
/stats?start_time=2026-06-19T09:00:00Z&end_time=2026-06-19T11:00:00Z
```

Response example:

```json
{
  "start_time": "2026-06-19T09:00:00Z",
  "end_time": "2026-06-19T11:00:00Z",
  "counts": {
    "order.created": 2,
    "user.signup": 5
  }
}
```

### `GET /health`

Returns:

```json
{
  "status": "ok"
}
```

Response headers include `X-Request-ID`.

## Testing

```bash
pytest -q
```

CI automation is defined in [.github/workflows/ci.yml](.github/workflows/ci.yml) and runs unit/integration tests plus the smoke script.

## DigitalOcean App Platform

Use source-based deployment.

- Run command: `uvicorn app.main:app --host 0.0.0.0 --port 8080`
- Health check path: `/health`
- Repo source: `sonobi-ucf-hackathon/sample_do`
- Python version: `.python-version` with `3.13`

Compatibility notes:

- `requirements.txt` contains runtime-only dependencies for deployment.
- `requirements-dev.txt` includes local/test dependencies.
- `pydantic` is pinned to a modern compatible range (`>=2.11,<3`) to avoid old `pydantic-core` builds on newer Python runtimes.
- `runtime.txt` is no longer used.
- The root [main.py](main.py) file is a compatibility shim so the app still starts if the platform launches `main:app`.
- The unit-test structure intentionally mirrors the app structure so new source modules should get a corresponding test module in the same subfolder pattern.

## Current Limits

- Storage is in-memory and non-persistent
- Data is instance-local
- Restarting the service clears all events
- Multiple instances do not share state

## Next Improvements

If you were continuing this project, the highest-value upgrades would be:

1. Add a second storage backend
Keep the current store abstraction and add a Postgres-backed implementation to demonstrate backend interchangeability.

2. Add metrics for live operations
Expose counters and latency metrics for ingest and stats endpoints.

3. Add retention and pruning controls
Introduce data retention configuration for long-running instances.

4. Harden concurrency and scale behavior
Validate behavior under concurrent ingest load and multiple process deployments.
