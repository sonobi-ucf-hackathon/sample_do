# AI Context: FastAPI Event Ingestion Bootstrap for 3-Hour Interview

Use this file as loaded AI context before asking the model to generate a plan and execute implementation.

## Objective
Build and deploy a production-minded FastAPI REST service in a 3-hour coding session.

Must-haves:
- Clear architecture and separation of concerns
- Validation and consistent error responses
- Automated tests
- Operational basics (logging, health endpoint, config)
- Deployment to DigitalOcean App Platform

## Preferred Architecture
Use this layered structure:

- app/main.py: app factory and bootstrap
- app/api/handlers.py: HTTP endpoints only, thin handlers
- app/dependencies.py: dependency injection wiring only
- app/services/: business workflows
- app/helpers/: pure domain helper logic
- app/storage/store.py: storage contract (interface)
- app/storage/in_memory_event_store.py: initial in-memory store implementation
- app/schemas/: request and response schemas
- app/models/: internal domain records
- app/core/config.py: environment-driven settings
- app/core/logging.py: centralized logging setup
- app/core/middleware.py + app/core/request_context.py: request ID correlation
- app/core/errors.py: global exception handlers

## Design Rules
1. Keep route handlers thin.
2. Keep dependency construction out of handlers.
3. Business logic belongs in services.
4. Aggregation and reusable pure logic belong in helpers.
5. Storage access goes through an abstraction boundary.
6. Validation is strict and explicit.
7. Return consistent JSON error envelope.
8. Add request ID to response headers and logs.

## API Baseline
Implement at minimum:
- GET /health
- POST /events
- GET /stats

Event payload baseline:
- type: string (trimmed, non-empty)
- timestamp: ISO-8601 datetime
- payload: object

Stats query baseline:
- start_time
- end_time
- counts grouped by event type

## Error Handling Contract
Use global handlers with consistent envelope:
- VALIDATION_ERROR for request validation failures
- HTTP_ERROR for known HTTP exceptions
- INTERNAL_SERVER_ERROR for unexpected exceptions

Map invalid stats range (start_time > end_time) to HTTP 400.

## Storage Guidance
Start with thread-safe in-memory singleton store for speed.

Store record fields:
- id
- type
- timestamp
- payload
- ingested_at

Provide contract methods:
- add_event
- list_events
- clear

## Testing Strategy (High Signal)
Mirror source structure in tests.

Minimum test suites:
- unit/helpers: aggregation logic
- unit/services: ingestion and stats services
- unit/storage: store behavior and contract
- unit/schemas: schema normalization and validation
- unit/dependencies: dependency provider wiring
- integration: API happy path and error path

Minimum integration checks:
- health returns ok
- events ingestion returns 201 and event_id
- stats aggregates correctly
- invalid range returns 400 with expected error envelope
- request ID header is present and propagated

## Operational Basics
- Configure log level via env
- Add request ID correlation in logs
- Add middleware that sets X-Request-ID on responses
- Keep environment config centralized in app/core/config.py

## Deployment: DigitalOcean App Platform
Use source-based deployment.

Required runtime expectations:
- Run command: uvicorn app.main:app --host 0.0.0.0 --port 8080
- Health check path: /health
- Python version pinned via .python-version
- Keep root main.py shim importing app.main:app for compatibility

Dependencies discipline:
- requirements.txt for runtime only
- requirements-dev.txt for test/dev tools

## CI and Automation
Add a lightweight workflow under .github/workflows/ci.yml:
- install deps
- run tests
- start app
- run smoke checks

Recommended verification commands during implementation:
- pytest -q
- pytest tests/unit -q
- pytest tests/integration -q
- ./scripts/smoke_test.sh http://localhost:8000

GitHub automation behavior to expect:
- CI runs on push
- CI runs on pull_request
- workflow name: CI

## Time-Boxed Execution Plan (3 Hours)
0:00-0:20
- Scaffold project structure
- Add app factory, routing skeleton, schemas

0:20-1:10
- Implement in-memory store, services, helper aggregation
- Wire dependencies

1:10-1:40
- Add exception handlers, logging, request ID middleware
- Finalize endpoint contracts

1:40-2:20
- Implement unit tests and integration tests
- Fix failures and edge cases

2:20-2:45
- Prepare deployment config for DigitalOcean
- Validate health endpoint and run command

2:45-3:00
- Final README notes: architecture, trade-offs, limits, scale path
- Final smoke run

## Known Trade-Offs to State in Review
- In-memory storage is non-persistent and instance-local
- Horizontal scale needs shared persistence (Postgres/Redis)
- Current focus is correctness, clarity, and deployability within time box

## Reusable Prompt to Give AI
Use this prompt after loading this context file:

Build a production-minded FastAPI event ingestion service from scratch using the architecture and constraints in the loaded context. First generate a concise step-by-step plan, then execute it end-to-end by creating files, implementing code, adding tests, and preparing DigitalOcean deployment config. Keep handlers thin, use dependency injection, add structured error handling, include request ID middleware/log correlation, and mirror tests to source structure. Use in-memory storage behind an abstraction for v1. Run tests and fix issues until green. Finally summarize architecture, trade-offs, and deployment steps.

## Definition of Done
- All baseline endpoints implemented
- Validation and error envelopes consistent
- Unit + integration tests passing
- Smoke test passes against running app
- Middleware, logging, and health check in place
- DigitalOcean run configuration ready
- README includes architecture and trade-offs
