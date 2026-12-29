"""Service-layer integration tests against a temporary file-backed SQLite database."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import func, select
from sqlalchemy.orm import sessionmaker

from app import repository, service
from app.db import create_sqlite_engine
from app.domain import SessionStatus
from app.models import Interruption, WorkSession
from app.service import DatabaseBusyError, InvalidTransitionAppError, SessionNotFoundError


class MutableClock:
    """Deterministic UTC clock for testing deadlines and timeouts without sleeping."""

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


def _setup_temp_db(tmp_path: Path, *, busy_timeout_ms: int = 5000):
    db_file = tmp_path / "service_test.db"
    db_url = f"sqlite:///{db_file.as_posix()}"
    engine = create_sqlite_engine(db_url, busy_timeout_ms=busy_timeout_ms)
    cfg = Config(str(Path(__file__).resolve().parent.parent / "alembic.ini"))
    cfg.cmd_opts = type("CmdOpts", (), {"x": [f"db_url={db_url}"]})()
    command.upgrade(cfg, "head")
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    return engine, factory


def test_full_lifecycle_and_pause_threshold(tmp_path: Path) -> None:
    engine, SessionFactory = _setup_temp_db(tmp_path)
    clock = MutableClock(utc(8, 55))

    try:
        with SessionFactory() as db:
            created = service.create_session(db, clock, title="Deep focus", goal="Build core", duration=50)
            assert created.status == SessionStatus.SCHEDULED
            assert created.elapsed_seconds == 0

        clock.set(utc(9, 0))
        with SessionFactory() as db:
            started = service.start_session(db, clock, session_id=created.id)
            assert started.status == SessionStatus.ACTIVE
            assert started.start_time == utc(9, 0)

        for idx, minute in enumerate((10, 20, 30), start=1):
            clock.set(utc(9, minute))
            with SessionFactory() as db:
                paused = service.pause_session(db, clock, session_id=created.id, reason=f"Break {idx}")
                assert paused.status == SessionStatus.PAUSED
                assert paused.pause_count == idx
                assert paused.abandon_at == utc(9, minute) + timedelta(minutes=50)

            clock.set(utc(9, minute + 2))
            with SessionFactory() as db:
                resumed = service.resume_session(db, clock, session_id=created.id)
                assert resumed.status == SessionStatus.ACTIVE
                assert resumed.abandon_at is None

        clock.set(utc(9, 40))
        with SessionFactory() as db:
            interrupted = service.pause_session(db, clock, session_id=created.id, reason="Fourth break")
            assert interrupted.status == SessionStatus.INTERRUPTED
            assert interrupted.pause_count == 4
            assert interrupted.end_time == utc(9, 40)
            assert interrupted.elapsed_seconds == 2400
    finally:
        engine.dispose()


def test_late_resume_persists_abandonment_and_startup_reconciles(tmp_path: Path) -> None:
    engine, SessionFactory = _setup_temp_db(tmp_path)
    clock = MutableClock(utc(8, 55))

    try:
        with SessionFactory() as db:
            s1 = service.create_session(db, clock, title="Late resume", goal=None, duration=50)
            s2 = service.create_session(db, clock, title="Restart sweep", goal=None, duration=50)

        clock.set(utc(9, 0))
        with SessionFactory() as db:
            service.start_session(db, clock, session_id=s1.id)
            service.start_session(db, clock, session_id=s2.id)

        clock.set(utc(9, 10))
        with SessionFactory() as db:
            service.pause_session(db, clock, session_id=s1.id, reason="Call")
            service.pause_session(db, clock, session_id=s2.id, reason="Errand")

        # Exactly at 10:00 (50 mins after 09:10), both pauses expire.
        clock.set(utc(10, 0))
        with SessionFactory() as db:
            with pytest.raises(InvalidTransitionAppError) as exc:
                service.resume_session(db, clock, session_id=s1.id)
            assert exc.value.code == "pause_expired"
            assert exc.value.status == SessionStatus.ABANDONED

        # Confirm s1 abandonment was committed despite 409 exception
        with SessionFactory() as db:
            s1_row = db.get(WorkSession, s1.id)
            assert s1_row is not None
            assert s1_row.status == SessionStatus.ABANDONED.value
            assert s1_row.end_time == utc(10, 0)

            # Startup reconciliation should update s2 too
            reconciled = service.reconcile_expired_pauses(db, clock)
            assert reconciled == 1
            s2_row = db.get(WorkSession, s2.id)
            assert s2_row is not None
            assert s2_row.status == SessionStatus.ABANDONED.value
            assert s2_row.end_time == utc(10, 0)
    finally:
        engine.dispose()


def test_concurrent_pause_serializes_and_allows_only_one_interruption(tmp_path: Path) -> None:
    engine, SessionFactory = _setup_temp_db(tmp_path, busy_timeout_ms=5000)
    clock = MutableClock(utc(9, 0))

    try:
        with SessionFactory() as db:
            created = service.create_session(db, clock, title="Concurrent", goal=None, duration=50)
            service.start_session(db, clock, session_id=created.id)

        def attempt_pause(reason: str) -> str:
            with SessionFactory() as local_db:
                try:
                    service.pause_session(local_db, clock, session_id=created.id, reason=reason)
                    return "ok"
                except InvalidTransitionAppError:
                    return "conflict"

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt_pause, ["Pause A", "Pause B"]))

        assert sorted(results) == ["conflict", "ok"]
        with SessionFactory() as db:
            total_interruptions = db.scalar(
                select(func.count(Interruption.id)).where(Interruption.session_id == created.id)
            )
            assert total_interruptions == 1
    finally:
        engine.dispose()


def test_atomicity_rolls_back_interruption_if_session_update_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    engine, SessionFactory = _setup_temp_db(tmp_path)
    clock = MutableClock(utc(9, 0))

    try:
        with SessionFactory() as db:
            created = service.create_session(db, clock, title="Atomic", goal=None, duration=50)
            service.start_session(db, clock, session_id=created.id)

        def _boom(*_args, **_kwargs) -> None:
            raise RuntimeError("Simulated persistence failure")

        monkeypatch.setattr(repository, "update_session_state", _boom)

        clock.set(utc(9, 10))
        with SessionFactory() as db:
            with pytest.raises(RuntimeError, match="Simulated persistence failure"):
                service.pause_session(db, clock, session_id=created.id, reason="Should rollback")

        with SessionFactory() as db:
            row = db.get(WorkSession, created.id)
            assert row is not None
            assert row.status == SessionStatus.ACTIVE.value
            count = db.scalar(
                select(func.count(Interruption.id)).where(Interruption.session_id == created.id)
            )
            assert count == 0
    finally:
        engine.dispose()


def test_sqlite_busy_raises_database_busy_error(tmp_path: Path) -> None:
    engine1, Factory1 = _setup_temp_db(tmp_path, busy_timeout_ms=100)
    db_file = tmp_path / "service_test.db"
    engine2 = create_sqlite_engine(f"sqlite:///{db_file.as_posix()}", busy_timeout_ms=100)
    Factory2 = sessionmaker(bind=engine2, autoflush=False, autocommit=False, expire_on_commit=False)
    clock = MutableClock(utc(9, 0))

    try:
        with Factory1() as db1:
            created = service.create_session(db1, clock, title="Lock test", goal=None, duration=50)

        with Factory1() as lock_holder:
            repository.begin_immediate(lock_holder)
            lock_holder.execute(select(func.count(WorkSession.id)))
            with Factory2() as contender:
                with pytest.raises(DatabaseBusyError):
                    service.start_session(contender, clock, session_id=created.id)
            lock_holder.rollback()

        with Factory2() as db2:
            with pytest.raises(SessionNotFoundError):
                service.start_session(db2, clock, session_id=9999)
    finally:
        engine2.dispose()
        engine1.dispose()
