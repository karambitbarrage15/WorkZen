"""Database engine, SQLite/PostgreSQL connection hooks, and FastAPI dependencies."""

from __future__ import annotations

import os
from collections.abc import Callable, Generator
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "deepwork.db"
DEFAULT_BUSY_TIMEOUT_MS = 5000


def _normalize_database_url(raw_url: str) -> str:
    if raw_url.startswith("postgres://"):
        return "postgresql+psycopg://" + raw_url[len("postgres://") :]
    if raw_url.startswith("postgresql://"):
        return "postgresql+psycopg://" + raw_url[len("postgresql://") :]
    return raw_url


def get_database_url() -> str:
    """Resolve database URL from env (Neon/Postgres on Vercel) or local deepwork.db."""
    for var_name in ("DEEPWORK_DATABASE_URL", "DATABASE_URL", "POSTGRES_URL"):
        override = os.getenv(var_name)
        if override and override.strip():
            return _normalize_database_url(override.strip())
    return f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"


def create_sqlite_engine(
    database_url: str | None = None,
    *,
    busy_timeout_ms: int = DEFAULT_BUSY_TIMEOUT_MS,
) -> Engine:
    """Create a SQLAlchemy engine configured for SQLite locally or Postgres on Vercel."""
    url = _normalize_database_url(database_url) if database_url else get_database_url()
    connect_args: dict[str, object] = {}
    engine_kwargs: dict[str, object] = {"future": True}

    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
        connect_args["timeout"] = max(busy_timeout_ms / 1000.0, 0.05)
    elif url.startswith("postgresql"):
        connect_args["connect_timeout"] = 10
        if os.getenv("VERCEL"):
            # Serverless functions rely on Neon's external PgBouncer pooler.
            engine_kwargs["poolclass"] = NullPool
        else:
            engine_kwargs["pool_pre_ping"] = True
            engine_kwargs["pool_recycle"] = 300

    db_engine = create_engine(url, connect_args=connect_args, **engine_kwargs)

    if url.startswith("sqlite"):
        @event.listens_for(db_engine, "connect")
        def _configure_sqlite_connection(dbapi_connection, _connection_record) -> None:
            # Manage transaction boundaries explicitly so BEGIN IMMEDIATE can run safely.
            dbapi_connection.isolation_level = None
            cursor = dbapi_connection.cursor()
            try:
                cursor.execute("PRAGMA foreign_keys = ON")
                cursor.execute(f"PRAGMA busy_timeout = {int(busy_timeout_ms)}")
            finally:
                cursor.close()

        @event.listens_for(db_engine, "begin")
        def _begin_sqlite_transaction(conn) -> None:
            mode = conn.get_execution_options().get("sqlite_begin_mode", "BEGIN")
            if mode not in {"BEGIN", "BEGIN IMMEDIATE", "BEGIN EXCLUSIVE"}:
                mode = "BEGIN"
            conn.exec_driver_sql(mode)

    return db_engine


engine = create_sqlite_engine()
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def utc_now() -> datetime:
    """Return the current timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


def get_db() -> Generator[Session, None, None]:
    """Yield one database session per request and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_clock() -> Callable[[], datetime]:
    """Provide the UTC clock callable as an overridable FastAPI dependency."""
    return utc_now
