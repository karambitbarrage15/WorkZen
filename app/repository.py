"""SQLAlchemy queries and writes for sessions and interruptions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain import SessionStatus, ensure_utc
from app.models import Interruption, WorkSession


@dataclass(frozen=True)
class SessionRowView:
    """A session ORM instance paired with its aggregated pause count and latest pause."""

    session: WorkSession
    pause_count: int
    latest_pause_time: datetime | None


def _pause_aggregate_subquery(session_id: int | None = None):
    stmt = select(
        Interruption.session_id.label("session_id"),
        func.count(Interruption.id).label("pause_count"),
        func.max(Interruption.pause_time).label("latest_pause_time"),
    )
    if session_id is not None:
        stmt = stmt.where(Interruption.session_id == session_id)
    return stmt.group_by(Interruption.session_id).subquery()


def _normalize_latest_pause(value: datetime | str | None) -> datetime | None:
    if value is None:
        return None
    return ensure_utc(value)


def _is_sqlite_session(db: Session) -> bool:
    bind = db.get_bind()
    return bind.dialect.name == "sqlite"


def begin_immediate(db: Session) -> None:
    """Acquire an immediate SQLite write lock or open a Postgres transaction."""
    if _is_sqlite_session(db):
        if not db.in_transaction():
            db.connection(execution_options={"sqlite_begin_mode": "BEGIN IMMEDIATE"})
    elif not db.in_transaction():
        db.begin()


def create_session(
    db: Session,
    *,
    title: str,
    goal: str | None,
    scheduled_duration: int,
    created_at: datetime,
) -> WorkSession:
    """Insert a newly scheduled work session and flush to obtain its ID."""
    record = WorkSession(
        title=title,
        goal=goal,
        scheduled_duration=scheduled_duration,
        status=SessionStatus.SCHEDULED.value,
        created_at=ensure_utc(created_at),
    )
    db.add(record)
    db.flush()
    return record


def get_session_with_pauses(db: Session, session_id: int) -> SessionRowView | None:
    """Load one session alongside its pause count and latest pause timestamp."""
    if not _is_sqlite_session(db):
        # On PostgreSQL, lock the target row explicitly before reading interruption aggregates.
        locked_session = db.execute(
            select(WorkSession).where(WorkSession.id == session_id).with_for_update()
        ).scalar_one_or_none()
        if locked_session is None:
            return None
        agg_row = db.execute(
            select(
                func.count(Interruption.id).label("pause_count"),
                func.max(Interruption.pause_time).label("latest_pause_time"),
            ).where(Interruption.session_id == session_id)
        ).one()
        return SessionRowView(
            session=locked_session,
            pause_count=int(agg_row[0] or 0),
            latest_pause_time=_normalize_latest_pause(agg_row[1]),
        )

    pause_agg = _pause_aggregate_subquery(session_id)
    stmt = (
        select(
            WorkSession,
            func.coalesce(pause_agg.c.pause_count, 0).label("pause_count"),
            pause_agg.c.latest_pause_time.label("latest_pause_time"),
        )
        .outerjoin(pause_agg, pause_agg.c.session_id == WorkSession.id)
        .where(WorkSession.id == session_id)
    )
    row = db.execute(stmt).first()
    if row is None:
        return None
    return SessionRowView(
        session=row[0],
        pause_count=int(row[1]),
        latest_pause_time=_normalize_latest_pause(row[2]),
    )


def list_sessions_with_pauses(db: Session) -> list[SessionRowView]:
    """Load all sessions with aggregated pause metrics ordered newest-first."""
    pause_agg = _pause_aggregate_subquery()
    stmt = (
        select(
            WorkSession,
            func.coalesce(pause_agg.c.pause_count, 0).label("pause_count"),
            pause_agg.c.latest_pause_time.label("latest_pause_time"),
        )
        .outerjoin(pause_agg, pause_agg.c.session_id == WorkSession.id)
        .order_by(WorkSession.created_at.desc(), WorkSession.id.desc())
    )
    return [
        SessionRowView(
            session=row[0],
            pause_count=int(row[1]),
            latest_pause_time=_normalize_latest_pause(row[2]),
        )
        for row in db.execute(stmt).all()
    ]


def list_paused_sessions_with_latest_pause(db: Session) -> list[SessionRowView]:
    """Load all currently paused rows alongside their latest pause timestamp."""
    pause_agg = _pause_aggregate_subquery()
    stmt = (
        select(
            WorkSession,
            func.coalesce(pause_agg.c.pause_count, 0).label("pause_count"),
            pause_agg.c.latest_pause_time.label("latest_pause_time"),
        )
        .outerjoin(pause_agg, pause_agg.c.session_id == WorkSession.id)
        .where(WorkSession.status == SessionStatus.PAUSED.value)
    )
    return [
        SessionRowView(
            session=row[0],
            pause_count=int(row[1]),
            latest_pause_time=_normalize_latest_pause(row[2]),
        )
        for row in db.execute(stmt).all()
    ]


def add_interruption(
    db: Session,
    *,
    session_id: int,
    reason: str,
    pause_time: datetime,
) -> Interruption:
    """Insert an interruption record and flush it within the active transaction."""
    interruption = Interruption(
        session_id=session_id,
        reason=reason,
        pause_time=ensure_utc(pause_time),
    )
    db.add(interruption)
    db.flush()
    return interruption


def update_session_state(
    work_session: WorkSession,
    *,
    status: SessionStatus,
    start_time: datetime | None,
    end_time: datetime | None,
) -> None:
    """Apply lifecycle column updates onto an ORM session instance."""
    work_session.status = status.value
    work_session.start_time = ensure_utc(start_time) if start_time is not None else None
    work_session.end_time = ensure_utc(end_time) if end_time is not None else None
