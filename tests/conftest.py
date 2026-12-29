"""Shared pytest fixtures for HTTP integration tests."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.db import create_sqlite_engine, get_clock, get_db
from main import create_app


class MutableClock:
    """Deterministic UTC clock shared across TestClient requests."""

    def __init__(self, initial: datetime) -> None:
        self.current = initial

    def __call__(self) -> datetime:
        return self.current

    def set(self, dt: datetime) -> None:
        self.current = dt

    def advance(self, **kwargs: int) -> None:
        self.current = self.current + timedelta(**kwargs)


def utc(hour: int, minute: int = 0, second: int = 0, day: int = 18) -> datetime:
    return datetime(2026, 4, day, hour, minute, second, tzinfo=timezone.utc)


@pytest.fixture()
def test_env(tmp_path: Path):
    """Provision an isolated migrated SQLite file and FastAPI app with overridden dependencies."""
    db_file = tmp_path / "api_test.db"
    db_url = f"sqlite:///{db_file.as_posix()}"

    cfg = Config(str(Path(__file__).resolve().parent.parent / "alembic.ini"))
    cfg.cmd_opts = type("CmdOpts", (), {"x": [f"db_url={db_url}"]})()
    command.upgrade(cfg, "head")

    engine = create_sqlite_engine(db_url, busy_timeout_ms=5000)
    SessionFactory = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )
    clock = MutableClock(utc(8, 55, 0))
    application = create_app()

    def override_get_db():
        db = SessionFactory()
        try:
            yield db
        finally:
            db.close()

    def override_get_clock():
        return clock

    application.dependency_overrides[get_db] = override_get_db
    application.dependency_overrides[get_clock] = override_get_clock

    try:
        yield {
            "app": application,
            "clock": clock,
            "db_file": db_file,
            "engine": engine,
            "SessionFactory": SessionFactory,
        }
    finally:
        application.dependency_overrides.clear()
        engine.dispose()


@pytest.fixture()
def client(test_env):
    """FastAPI TestClient running lifespan against the isolated test environment."""
    with TestClient(test_env["app"]) as test_client:
        yield test_client
