"""Transactional application service coordinating lifecycle rules and persistence."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app import repository
from app.domain import (
    TERMINAL_STATUSES,
    SessionStatus,
    SummaryStats,
    TransitionError,
    TransitionPlan,
    calculate_history_summary,
    compute_abandon_at,
    compute_elapsed_seconds,
    ensure_utc,
    is_pause_expired,
    plan_complete,
    plan_pause,
    plan_resume,
    plan_start,
    reconcile_pause_expiry,
)
from app.models import WorkSession


class SessionNotFoundError(Exception):
    """Raised when a requested session ID does not exist."""

    def __init__(self, session_id: int) -> None:
        super().__init__(f"Session {session_id} was not found.")
        self.session_id = session_id


class InvalidTransitionAppError(Exception):
    """Raised when an action cannot be applied in the current lifecycle state."""

    def __init__(self, code: str, status: SessionStatus, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.status = status
        self.message = message


class DatabaseBusyError(Exception):
    """Raised when SQLite remains locked beyond the bounded wait timeout."""

    def __init__(self, message: str = "Database is busy; please retry.") -> None:
        super().__init__(message)
        self.message = message


@dataclass(frozen=True)
class SessionView:
    """Read projection of a session matching the HTTP contract."""

    id: int
    title: str
    goal: str | None
    scheduled_duration: int
    status: SessionStatus
    created_at: datetime
    start_time: datetime | None
    end_time: datetime | None
    pause_count: int
    elapsed_seconds: int
    abandon_at: datetime | None


@dataclass(frozen=True)
class HistoryView:
    """History listing paired with terminal-session aggregate statistics."""

    items: list[SessionView]
    summary: SummaryStats


def _is_sqlite_busy_error(exc: OperationalError) -> bool:
    detail = str(exc).lower()
    return "locked" in detail or "busy" in detail


def _build_session_view(
    work_session: WorkSession,
    *,
    pause_count: int,
    latest_pause_time: datetime | None,
    now: datetime,
) -> SessionView:
    raw_status = SessionStatus(work_session.status)
    effective_status, effective_end_time, abandon_at = reconcile_pause_expiry(
        raw_status,
        work_session.end_time,
        latest_pause_time,
        work_session.scheduled_duration,
        now,
    )
    start_utc = ensure_utc(work_session.start_time) if work_session.start_time is not None else None
    elapsed = compute_elapsed_seconds(effective_status, start_utc, effective_end_time, now)
    return SessionView(
        id=work_session.id,
        title=work_session.title,
        goal=work_session.goal,
        scheduled_duration=work_session.scheduled_duration,
        status=effective_status,
        created_at=ensure_utc(work_session.created_at),
        start_time=start_utc,
        end_time=effective_end_time,
        pause_count=pause_count,
        elapsed_seconds=elapsed,
        abandon_at=abandon_at,
    )


def _acquire_write_lock(db: Session) -> None:
    try:
        repository.begin_immediate(db)
    except OperationalError as exc:
        db.rollback()
        if _is_sqlite_busy_error(exc):
            raise DatabaseBusyError() from exc
        raise


def _reconcile_if_expired(
    db: Session,
    row_view: repository.SessionRowView,
    now: datetime,
) -> None:
    """Persist abandonment before rejecting a command on an expired pause."""
    record = row_view.session
    current_status = SessionStatus(record.status)
    if not is_pause_expired(
        current_status,
        row_view.latest_pause_time,
        record.scheduled_duration,
        now,
    ):
        return

    assert row_view.latest_pause_time is not None
    abandon_time = compute_abandon_at(row_view.latest_pause_time, record.scheduled_duration)
    repository.update_session_state(
        record,
        status=SessionStatus.ABANDONED,
        start_time=record.start_time,
        end_time=abandon_time,
    )
    db.commit()
    raise InvalidTransitionAppError(
        code="pause_expired",
        status=SessionStatus.ABANDONED,
        message="Session pause expired and was marked abandoned.",
    )


def _execute_transition(
    db: Session,
    session_id: int,
    clock: Callable[[], datetime],
    planner: Callable[[repository.SessionRowView, datetime], TransitionPlan],
) -> SessionView:
    _acquire_write_lock(db)
    try:
        now = ensure_utc(clock())
        row_view = repository.get_session_with_pauses(db, session_id)
        if row_view is None:
            db.rollback()
            raise SessionNotFoundError(session_id)

        _reconcile_if_expired(db, row_view, now)

        try:
            plan = planner(row_view, now)
        except TransitionError as exc:
            db.rollback()
            raise InvalidTransitionAppError(
                code=exc.code,
                status=exc.current_status,
                message=exc.message,
            ) from exc

        pause_count = row_view.pause_count
        latest_pause_time = row_view.latest_pause_time
        if plan.add_interruption_reason is not None and plan.interruption_time is not None:
            repository.add_interruption(
                db,
                session_id=row_view.session.id,
                reason=plan.add_interruption_reason,
                pause_time=plan.interruption_time,
            )
            pause_count += 1
            latest_pause_time = plan.interruption_time

        repository.update_session_state(
            row_view.session,
            status=plan.new_status,
            start_time=plan.start_time,
            end_time=plan.end_time,
        )
        db.commit()
        return _build_session_view(
            row_view.session,
            pause_count=pause_count,
            latest_pause_time=latest_pause_time,
            now=now,
        )
    except (SessionNotFoundError, InvalidTransitionAppError, DatabaseBusyError):
        raise
    except OperationalError as exc:
        db.rollback()
        if _is_sqlite_busy_error(exc):
            raise DatabaseBusyError() from exc
        raise
    except Exception:
        db.rollback()
        raise


def create_session(
    db: Session,
    clock: Callable[[], datetime],
    *,
    title: str,
    goal: str | None,
    duration: int,
) -> SessionView:
    """Schedule a new work session in a serialized write transaction."""
    _acquire_write_lock(db)
    try:
        now = ensure_utc(clock())
        clean_title = title.strip()
        clean_goal = goal.strip() if goal is not None and goal.strip() else None
        record = repository.create_session(
            db,
            title=clean_title,
            goal=clean_goal,
            scheduled_duration=duration,
            created_at=now,
        )
        db.commit()
        return _build_session_view(
            record,
            pause_count=0,
            latest_pause_time=None,
            now=now,
        )
    except OperationalError as exc:
        db.rollback()
        if _is_sqlite_busy_error(exc):
            raise DatabaseBusyError() from exc
        raise
    except Exception:
        db.rollback()
        raise


def start_session(
    db: Session,
    clock: Callable[[], datetime],
    *,
    session_id: int,
) -> SessionView:
    """Start a scheduled session."""
    return _execute_transition(
        db,
        session_id,
        clock,
        lambda row, now: plan_start(SessionStatus(row.session.status), now),
    )


def pause_session(
    db: Session,
    clock: Callable[[], datetime],
    *,
    session_id: int,
    reason: str,
) -> SessionView:
    """Pause an active session with an interruption reason."""
    return _execute_transition(
        db,
        session_id,
        clock,
        lambda row, now: plan_pause(
            SessionStatus(row.session.status),
            row.session.start_time,
            row.pause_count,
            reason,
            now,
        ),
    )


def resume_session(
    db: Session,
    clock: Callable[[], datetime],
    *,
    session_id: int,
) -> SessionView:
    """Resume a paused session before abandonment."""
    return _execute_transition(
        db,
        session_id,
        clock,
        lambda row, now: plan_resume(
            SessionStatus(row.session.status),
            row.session.start_time,
            row.latest_pause_time,
            row.session.scheduled_duration,
            now,
        ),
    )


def complete_session(
    db: Session,
    clock: Callable[[], datetime],
    *,
    session_id: int,
) -> SessionView:
    """Complete an active session and classify on-time vs overdue."""
    return _execute_transition(
        db,
        session_id,
        clock,
        lambda row, now: plan_complete(
            SessionStatus(row.session.status),
            row.session.start_time,
            row.session.scheduled_duration,
            now,
        ),
    )


def reconcile_expired_pauses(db: Session, clock: Callable[[], datetime]) -> int:
    """Persist abandonment for any paused sessions whose timeout elapsed while offline."""
    _acquire_write_lock(db)
    try:
        now = ensure_utc(clock())
        paused_rows = repository.list_paused_sessions_with_latest_pause(db)
        updated = 0
        for row in paused_rows:
            record = row.session
            if is_pause_expired(
                SessionStatus(record.status),
                row.latest_pause_time,
                record.scheduled_duration,
                now,
            ):
                assert row.latest_pause_time is not None
                abandon_time = compute_abandon_at(
                    row.latest_pause_time,
                    record.scheduled_duration,
                )
                repository.update_session_state(
                    record,
                    status=SessionStatus.ABANDONED,
                    start_time=record.start_time,
                    end_time=abandon_time,
                )
                updated += 1
        db.commit()
        return updated
    except OperationalError as exc:
        db.rollback()
        if _is_sqlite_busy_error(exc):
            raise DatabaseBusyError() from exc
        raise
    except Exception:
        db.rollback()
        raise


def get_history(
    db: Session,
    clock: Callable[[], datetime],
    *,
    include_open: bool = False,
) -> HistoryView:
    """Return session history and terminal-only summary evaluated at one UTC timestamp."""
    now = ensure_utc(clock())
    rows = repository.list_sessions_with_pauses(db)

    views = [
        _build_session_view(
            row.session,
            pause_count=row.pause_count,
            latest_pause_time=row.latest_pause_time,
            now=now,
        )
        for row in rows
    ]

    summary = calculate_history_summary((item.status, item.pause_count) for item in views)
    items = (
        views
        if include_open
        else [item for item in views if item.status in TERMINAL_STATUSES]
    )
    return HistoryView(items=items, summary=summary)
