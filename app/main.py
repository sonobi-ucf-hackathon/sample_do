from fastapi import FastAPI

from app.api.handlers import router as events_router
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import RequestContextMiddleware


def create_app() -> FastAPI:
    configure_logging()

    app = FastAPI(
        title="Event Ingestion Service",
        version="0.1.0",
        description="REST API for event ingestion and aggregated event statistics.",
    )

    app.add_middleware(RequestContextMiddleware)
    app.include_router(events_router)
    register_exception_handlers(app)
    return app


app = create_app()
