## Sample Plan: FastAPI Event Ingestion Service

Use this as a reference implementation plan for another FastAPI project. It describes the architecture and rollout as if the project has already been built in this repo, so it can be copied and adapted with minimal changes.

### Goal

Build a production-minded FastAPI service that ingests events, stores them in memory for v1, and returns aggregated counts by event type for a time window. Keep the code organized so the storage backend can later be replaced without changing the API contract.

### Reference Architecture

1. API layer
Routes live in [app/api/handlers.py](app/api/handlers.py). Handlers stay thin and only coordinate request and response flow.

2. Dependency layer
FastAPI wiring lives in [app/dependencies.py](app/dependencies.py). This keeps dependency injection separate from business logic.

3. Service layer
Business workflows live in [app/services/ingestion_service.py](app/services/ingestion_service.py) and [app/services/stats_service.py](app/services/stats_service.py).

4. Domain logic
Aggregation lives in [app/helpers/aggregation.py](app/helpers/aggregation.py) as a pure function so it is easy to test and reuse.

5. Storage layer
In-memory event storage lives in [app/storage/in_memory_event_store.py](app/storage/in_memory_event_store.py). The store is process-local and thread-safe.

6. Storage abstraction
Store behavior is abstracted by [app/storage/store.py](app/storage/store.py), so a database-backed store can replace in-memory storage with minimal changes.

7. App bootstrap and error handling
Application startup is in [app/main.py](app/main.py). Consistent error handling lives in [app/core/errors.py](app/core/errors.py).

8. Deployment compatibility
DigitalOcean App Platform configuration lives in [.do/app.yaml](.do/app.yaml). A root [main.py](main.py) compatibility shim exists so the app still starts if the platform launches `main:app`.

### Implementation Phases

1. Define the API contract
Implement `POST /events`, `GET /stats`, and `GET /health` first so every other layer can be built against a stable interface.

2. Add validation and error shaping
Use strict Pydantic models for request validation and a consistent JSON error envelope for validation and HTTP failures.

3. Implement the in-memory store
Create a normalized event record with `id`, `type`, `timestamp`, `payload`, and `ingested_at`, then store it in a thread-safe in-memory list.

4. Add aggregation logic
Filter records by `timestamp`, group by `type`, sort the output deterministically, and return empty results cleanly when no events match.

5. Introduce dependency injection
Wire the store and service classes through FastAPI dependencies so route handlers do not need to know how the services are constructed.

6. Keep the route layer thin
Route functions should only validate input, call the service layer, and return response models.

7. Add operational concerns
Configure logging, exception handling, request ID middleware, a health endpoint, and env-driven settings.

8. Add tests
Cover unit behavior for the store and aggregation and integration behavior for the API endpoints.

Execution commands:
- `pytest -q`
- `pytest tests/unit -q`
- `pytest tests/integration -q`
- `./scripts/smoke_test.sh http://localhost:8000`

9. Prepare DigitalOcean deployment
Set the build and run commands, environment variables, and health check path so the app can be deployed from source.

10. Document limits and migration path
Record that v1 is in-memory only and explain how to move to persistent storage later without changing the API.

11. Add automation workflow
Add CI to run tests and smoke checks consistently on push and pull request.

Workflow behavior:
- Trigger on `push`
- Trigger on `pull_request`
- Execute tests, app startup, and smoke checks via [.github/workflows/ci.yml](.github/workflows/ci.yml)

### Files to Copy into a New Project

These files represent the reusable structure for another FastAPI service:

1. [app/main.py](app/main.py)
2. [app/api/__init__.py](app/api/__init__.py)
3. [app/api/handlers.py](app/api/handlers.py)
4. [app/dependencies.py](app/dependencies.py)
5. [app/core/__init__.py](app/core/__init__.py)
6. [app/core/config.py](app/core/config.py)
7. [app/core/errors.py](app/core/errors.py)
8. [app/core/logging.py](app/core/logging.py)
9. [app/core/middleware.py](app/core/middleware.py)
10. [app/core/request_context.py](app/core/request_context.py)
11. [app/models/__init__.py](app/models/__init__.py)
12. [app/models/event_record.py](app/models/event_record.py)
13. [app/schemas/__init__.py](app/schemas/__init__.py)
14. [app/schemas/event.py](app/schemas/event.py)
15. [app/services/__init__.py](app/services/__init__.py)
16. [app/storage/store.py](app/storage/store.py)
17. [app/storage/in_memory_event_store.py](app/storage/in_memory_event_store.py)
18. [app/helpers/aggregation.py](app/helpers/aggregation.py)
19. [app/services/ingestion_service.py](app/services/ingestion_service.py)
20. [app/services/stats_service.py](app/services/stats_service.py)
21. [tests/unit/storage/test_in_memory_event_store.py](tests/unit/storage/test_in_memory_event_store.py)
22. [tests/unit/helpers/test_aggregation.py](tests/unit/helpers/test_aggregation.py)
23. [tests/unit/services/test_ingestion_service.py](tests/unit/services/test_ingestion_service.py)
24. [tests/unit/services/test_stats_service.py](tests/unit/services/test_stats_service.py)
25. [tests/unit/schemas/test_event.py](tests/unit/schemas/test_event.py)
26. [tests/unit/dependencies/test_dependencies.py](tests/unit/dependencies/test_dependencies.py)
27. [tests/integration/test_events_api.py](tests/integration/test_events_api.py)
28. [tests/integration/test_stats_api.py](tests/integration/test_stats_api.py)
29. [scripts/run_dev.sh](scripts/run_dev.sh)
30. [scripts/smoke_test.sh](scripts/smoke_test.sh)
31. [.github/workflows/ci.yml](.github/workflows/ci.yml)
32. [requirements.txt](requirements.txt)
33. [requirements-dev.txt](requirements-dev.txt)
34. [.python-version](.python-version)
35. [.do/app.yaml](.do/app.yaml)
36. [Procfile](Procfile)
37. [README.md](README.md)
38. [main.py](main.py)

### DigitalOcean App Platform Settings

1. Source repository
Connect the GitHub repository and deploy from the `main` branch.

2. Run command
Use `uvicorn app.main:app --host 0.0.0.0 --port 8080`.

3. Health check
Use `/health`.

4. Python version
Pin Python with `.python-version` using major version `3.13` so the platform can apply the latest patch release.

5. Dependencies
Keep runtime dependencies in [requirements.txt](requirements.txt) and dev/test dependencies in [requirements-dev.txt](requirements-dev.txt).

6. Compatibility shim
Keep the root [main.py](main.py) file if the platform ever launches `main:app` instead of `app.main:app`.

### What This Sample Demonstrates

1. Clean separation of concerns
The API, dependency wiring, business logic, and persistence are separated into different modules.

2. Dependency injection
Services are provided through FastAPI dependencies instead of being constructed inline inside route handlers.

3. Testable domain logic
Aggregation is pure and independent from FastAPI so it is simple to unit test.

4. Deployment discipline
Runtime configuration is explicit and portable enough to adapt to another FastAPI project.

5. Migration readiness
The in-memory store can later be replaced with Postgres, Redis, or another backend while preserving the same API contract.

6. Clear code organization
Services stay separate from [app/helpers](app/helpers) and [app/utils](app/utils), which keeps domain logic easy to find.

7. Request traceability
Request IDs are propagated through middleware and available in logs for easier troubleshooting.

8. Delivery automation
A CI workflow runs tests and smoke checks for consistent validation.

### Validation Checklist

1. `POST /events` accepts valid input and returns an event ID.
2. Invalid payloads return structured validation errors.
3. `GET /stats` returns deterministic grouped counts for a given time window.
4. The app starts cleanly with the configured run command.
5. The `/health` endpoint returns `{"status": "ok"}`.
6. Deployment on DigitalOcean App Platform succeeds from source.
7. Each logic-bearing source module has at least one corresponding unit test module.
8. Unit test folders mirror source folders for easier navigation.
9. Smoke test passes against a running local server.

### Reuse Notes

1. For a new FastAPI project, keep the same layering pattern even if the domain changes.
2. Replace event-specific schemas, services, and tests with your own domain objects, but keep the API, dependency, and service split.
3. Keep a 1:1 habit between logic modules and unit test modules so coverage remains easy to reason about.
4. Mirror source folder structure inside `tests/unit` (for example `app/services` -> `tests/unit/services`).
5. Keep domain services separate from helpers and utils to make project structure easier to scan and maintain.
6. If the target platform requires a different port or entrypoint, update the app spec and compatibility shim together.

### Next Improvements

Current status:

1. Completed: structured logging and request correlation middleware are implemented.
2. Completed: runtime config is centralized in [app/core/config.py](app/core/config.py).
3. Partially completed: storage abstraction is in place with in-memory backing; next is adding a persistent backend.
4. Completed: failure-path tests were expanded for invalid ranges, empty windows, and store-write failures.
5. Completed: CI workflow was added in [.github/workflows/ci.yml](.github/workflows/ci.yml).
6. Completed: entrypoint, health check, and DigitalOcean assumptions are documented in [README.md](README.md).

Remaining high-value upgrades:

1. Add a second storage backend (for example Postgres) behind [app/storage/store.py](app/storage/store.py).
2. Add endpoint-level metrics for ingest volume and stats latency.
3. Add data retention and pruning configuration for long-running deployments.
