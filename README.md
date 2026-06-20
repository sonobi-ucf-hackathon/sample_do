# FastAPI Event Ingestion Service

Production-minded event ingestion API with in-memory storage and aggregated stats by type/time range.

## Features

- Ingest events via `POST /events`
- Query aggregated counts via `GET /stats`
- Strict request validation and consistent error shape
- Health endpoint for DigitalOcean App Platform checks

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

## Testing

```bash
pytest
```

## DigitalOcean App Platform

Use source-based deployment.

- Build command: `pip install -r requirements.txt`
- Run command: `uvicorn app.main:app --host 0.0.0.0 --port ${PORT}`
- Health check path: `/health`

Compatibility notes:

- `requirements.txt` contains runtime-only dependencies for deployment.
- `requirements-dev.txt` includes local/test dependencies.
- `pydantic` is pinned to a modern compatible range (`>=2.11,<3`) to avoid old `pydantic-core` builds on newer Python runtimes.
- Python is pinned to `3.11.9` in three places for App Platform compatibility:
  - `.do/app.yaml` via `BP_PYTHON_VERSION` (buildpack override)
  - `.python-version`
  - `runtime.txt`
- `.do/app.yaml` also sets `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1` at build time as a safety fallback when a wheel is unavailable.

If deployment logs still show Python `3.14`, ensure the app is using the repo `.do/app.yaml` spec and trigger a full redeploy from the latest commit.

## Current Limits

- Storage is in-memory and non-persistent
- Data is instance-local
- Restarting the service clears all events
