"""FastAPI application entry point for ResQFlow AI."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes.auth import router as auth_router
from api.routes.management import router as management_router
from api.routes.operations import router as operations_router
from core.config import get_settings
from core.database import SessionLocal, check_db_health, init_db
from core.errors import register_exception_handlers
from core.logging import logger
from data.seed_db import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize SQLite schema and seed initial data if empty."""
    init_db()
    with SessionLocal() as db:
        seed_database(db)
        # SessionLocal's context manager closes but does not commit. Persist the
        # seed explicitly so the first API request sees its demonstration data.
        db.commit()
    logger.info("ResQFlow AI database initialized and ready.")
    yield


settings = get_settings()

app = FastAPI(
    title="ResQFlow AI API",
    description="AI-Powered Emergency Response and Supply Chain Coordination Platform",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(auth_router)
app.include_router(operations_router)
app.include_router(management_router)


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    """Return service and database health status."""
    return {
        "status": "ok",
        "service": "resqflow-ai-backend",
        "database": check_db_health(),
    }
