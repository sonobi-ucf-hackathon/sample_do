## Plan: FastAPI Event Ingestion Service (In-Memory v1)

Build a production-minded FastAPI service in your current project root using in-memory storage for v1, with clean boundaries so you can swap to a database later without changing API contracts.

I could not save this to `/memories/session/plan.md` because no workspace is currently open in VS Code session storage. If you open the folder, I can persist the plan file for handoff.

**Proposed File Structure (v1)**  
Use your existing folders [app](app), [scripts](scripts), and [tests](tests), then add:

1. `app/main.py`  
2. `app/api/__init__.py`  
3. `app/api/events.py`  
4. `app/schemas/__init__.py`  
5. `app/schemas/event.py`  
6. `app/services/__init__.py`  
7. `app/services/event_store.py`  
8. `app/services/aggregation.py`  
9. `app/core/__init__.py`  
10. `app/core/config.py`  
11. `app/core/errors.py`  
12. `app/core/logging.py`  
13. `app/models/__init__.py`  
14. `app/models/event_record.py`  
15. `tests/unit/test_event_store.py`  
16. `tests/unit/test_aggregation.py`  
17. `tests/integration/test_events_api.py`  
18. `tests/integration/test_stats_api.py`  
19. `scripts/run_dev.sh`  
20. `scripts/smoke_test.sh`  
21. `requirements.txt`  
22. `.env.example`  
23. `README.md`  
24. `Procfile` (optional, for explicit start command on source-based deploys)  
25. `.do/app.yaml` (optional, for app spec deployment via CLI)

**Steps**

1. Define API contract first (*blocks all later steps*).  
Endpoint `POST /events`: accepts `type`, `timestamp`, and arbitrary `payload`.  
Endpoint `GET /stats`: returns counts grouped by event type for `start_time` to `end_time`.

2. Design validation and error model (*depends on 1*).  
Use strict request schema validation (required fields, timestamp format, payload object).  
Define consistent error response shape for 400/422/500 with actionable messages.

3. Implement in-memory store abstraction (*depends on 1, parallel with 2 after contracts are fixed*).  
Create an `EventStore` interface-like boundary and an in-memory implementation using thread-safe append/read strategy.  
Store normalized records (`id`, `type`, `timestamp`, `payload`, `ingested_at`).

4. Implement aggregation service (*depends on 3*).  
Filter by time window, group by event `type`, return deterministic sorted output.  
Define behavior for empty ranges and invalid ranges (`start > end`).

5. Wire FastAPI routes and dependency injection (*depends on 2, 3, 4*).  
`POST /events` calls store service.  
`GET /stats` calls aggregation service.  
Keep route layer thin; business logic remains in services.

6. Add production-minded operational concerns (*depends on 5*).  
Structured logging, request IDs/correlation IDs, health endpoint, env-driven config, global exception handlers, and sensible timeouts.

7. Add test coverage (*depends on 5, parallelizable between unit and integration*).  
Unit tests for store and aggregation edge cases.  
Integration tests for successful ingestion, invalid payloads, invalid time windows, and stats correctness.

8. Add cloud-deploy readiness artifacts (*depends on 6*).  
Prepare DigitalOcean App Platform source-based deployment (runtime, build command, run command, env vars).  
Document local run, App Platform deploy settings, and API examples in README.  
Keep `Dockerfile` as optional fallback only if you need custom OS packages or tighter runtime control.

9. Document v1 limits and v2 migration path (*depends on 8*).  
Explicitly note in-memory persistence is ephemeral and single-instance scoped.  
Define next step: swap `EventStore` implementation to Postgres/Redis while keeping API unchanged.

**Relevant Existing Paths**

1. [app](app) — application source root to expand with API/services/core modules.  
2. [app/routes](app/routes) — can be reused or replaced by `app/api` organization.  
3. [tests](tests) — test root for unit/integration suites.  
4. [tests/integration](tests/integration) — existing location for API integration tests.  
5. [scripts](scripts) — place for dev and smoke scripts.

**Verification**

1. Validate schema behavior: malformed payload, missing fields, bad timestamp, and out-of-order time range return correct errors.  
2. Validate aggregation: mixed event types across windows returns accurate grouped counts.  
3. Validate concurrency sanity: multiple rapid ingests still produce consistent counts.  
4. Validate observability: errors are logged with request context and no stack leakage in client response.  
5. Validate deployability: deploy from Git repo to DigitalOcean App Platform and execute smoke tests against the live endpoint.

**Scope Decisions**

1. Included: REST ingestion, in-memory event storage, stats aggregation by type/time range, validation, error handling, cloud-ready deployment setup for DigitalOcean App Platform.  
2. Excluded for v1: persistent database, auth/rate-limiting, background queueing, multi-instance consistency guarantees.  
3. Assumption: single service instance in v1; stats are computed from process memory only.

**Further Considerations**

1. Keep `app/routes` vs introduce `app/api`: recommendation is `app/api` for clearer API boundary, but either is fine if kept consistent.  
2. If you expect high event volume quickly, prioritize early migration to persistent storage (PostgreSQL) behind the same store interface.

**DigitalOcean App Platform Checklist**

1. App source
Connect your Git repository and choose the branch for deployment (for example, `main`).

2. Component type
Create a Web Service component (not a Worker), because this service exposes HTTP endpoints.

3. Runtime
Select Python runtime matching your local version.

4. Build command
Use:
- `pip install -r requirements.txt`

5. Run command
Use a production ASGI command bound to platform port:
- `uvicorn app.main:app --host 0.0.0.0 --port ${PORT}`

6. HTTP port
Rely on `${PORT}` injected by App Platform. Do not hardcode a fixed port.

7. Environment variables
Define at least:
- `APP_ENV=production`
- `LOG_LEVEL=INFO`
- Any app-specific settings from `.env.example`

8. Health check
Add a lightweight endpoint (for example `/health`) and configure App Platform health checks to use it.

9. Instance sizing
Start with smallest shared instance for v1 and scale up based on latency, error rate, and ingestion volume.

10. Logs and alerts
Verify runtime logs in App Platform and set alerts for deployment failure and high error rates.

11. Zero-downtime deploy safety
Ensure startup is fast and deterministic; avoid startup side effects that can fail rollout.

12. Post-deploy smoke tests
Run quick checks against live URL:
- `POST /events` with valid payload returns success
- `GET /stats` over known range returns expected counts
- Invalid payload returns structured validation errors