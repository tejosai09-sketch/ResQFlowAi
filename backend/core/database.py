"""SQLAlchemy database engine, session management, and transaction helpers."""

from collections.abc import Generator
from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from core.config import get_settings


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


def _resolve_sqlite_url() -> tuple[str, Path | None]:
    settings = get_settings()
    url = settings.database_url
    if url.startswith("sqlite:///"):
        raw_path = url.replace("sqlite:///", "", 1)
        path = Path(raw_path)
        if not path.is_absolute():
            backend_dir = Path(__file__).resolve().parent.parent
            path = (backend_dir / path).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{path.as_posix()}", path
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url, None


_DATABASE_URL, _SQLITE_PATH = _resolve_sqlite_url()

engine = create_engine(
    _DATABASE_URL,
    connect_args={"check_same_thread": False}
    if _DATABASE_URL.startswith("sqlite")
    else {},
    future=True,
    pool_pre_ping=True,
)

if _DATABASE_URL.startswith("sqlite"):

    @event.listens_for(engine, "connect")
    def _enable_sqlite_fk(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(
    bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
)


def get_db() -> Generator[Session, None, None]:
    """Yield a transactional SQLAlchemy session."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db() -> None:
    """Create all normalized tables if they do not exist."""
    import models.entities  # noqa: F401

    Base.metadata.create_all(bind=engine)


def check_db_health() -> dict[str, Any]:
    """Verify database connectivity and return basic diagnostics."""
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
        tables = conn.execute(
            text(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
        ).scalar()
    return {
        "connected": True,
        "engine": "sqlite" if _DATABASE_URL.startswith("sqlite") else "sql",
        "path": str(_SQLITE_PATH) if _SQLITE_PATH else "external",
        "table_count": int(tables or 0),
    }
