"""Domain enums and pure business rules for Deep Work Session Tracker."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum

MAX_RESUMABLE_PAUSES = 3
DEADLINE_SECONDS_PER_MINUTE = 66  # 10% grace over 60 seconds/minute
ABANDON_SECONDS_PER_MINUTE = 60  # 1x planned duration after latest pause


class SessionStatus(str, Enum):
    """Lifecycle states permitted for a work session."""

    SCHEDULED = "scheduled"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    INTERRUPTED = "interrupted"
    ABANDONED = "abandoned"
    OVERDUE = "overdue"


TERMINAL_STATUSES = frozenset(
    {
        SessionStatus.COMPLETED,
        SessionStatus.OVERDUE,
        SessionStatus.INTERRUPTED,
        SessionStatus.ABANDONED,
    }
)
OPEN_STATUSES = frozenset(
    {
        SessionStatus.SCHEDULED,
        SessionStatus.ACTIVE,
        SessionStatus.PAUSED,
    }
)


class TransitionError(Exception):
    """Raised when a lifecycle transition violates domain rules."""

    def __init__(self, code: str, current_status: SessionStatus, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.current_status = current_status
        self.message = message


@dataclass(frozen=True)
class TransitionPlan:
    """Resulting state changes produced by a valid lifecycle transition."""

    new_status: SessionStatus
    start_time: datetime | None = None
    end_time: datetime | None = None
    add_interruption_reason: str | None = None
    interruption_time: datetime | None = None


@dataclass(frozen=True)
class SummaryStats:
    """Aggregate productivity summary across terminal sessions."""

    total: int
    completed: int
    overdue: int
    interrupted: int
    abandoned: int
    total_pauses: int
    completion_ratio: float


def ensure_utc(value: datetime | str) -> datetime:
    """Normalize a datetime or ISO-8601 string to timezone-aware UTC."""
    if isinstance(value, str):
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    else:
        parsed = value
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def compute_deadline(start_time: datetime, scheduled_duration: int) -> datetime:
    """Return the exact completion deadline including the 10% allowance."""
    return ensure_utc(start_time) + timedelta(
        seconds=DEADLINE_SECONDS_PER_MINUTE * scheduled_duration
    )


def compute_abandon_at(latest_pause_time: datetime, scheduled_duration: int) -> datetime:
    """Return the instant when an unresumed pause becomes abandoned."""
    return ensure_utc(latest_pause_time) + timedelta(
        seconds=ABANDON_SECONDS_PER_MINUTE * scheduled_duration
    )


def is_pause_expired(
    status: SessionStatus,
    latest_pause_time: datetime | None,
    scheduled_duration: int,
    now: datetime,
) -> bool:
    """Return True if a paused session has reached its abandonment timeout."""
    if status != SessionStatus.PAUSED or latest_pause_time is None:
        return False
    return ensure_utc(now) >= compute_abandon_at(latest_pause_time, scheduled_duration)


def reconcile_pause_expiry(
    status: SessionStatus,
    end_time: datetime | None,
    latest_pause_time: datetime | None,
    scheduled_duration: int,
    now: datetime,
) -> tuple[SessionStatus, datetime | None, datetime | None]:
    """Compute effective status, end_time, and abandon_at at a single UTC timestamp."""
    normalized_end = ensure_utc(end_time) if end_time is not None else None
    if status != SessionStatus.PAUSED or latest_pause_time is None:
        return status, normalized_end, None

    abandon_at = compute_abandon_at(latest_pause_time, scheduled_duration)
    if ensure_utc(now) >= abandon_at:
        return SessionStatus.ABANDONED, abandon_at, None
    return SessionStatus.PAUSED, None, abandon_at


def compute_elapsed_seconds(
    status: SessionStatus,
    start_time: datetime | None,
    end_time: datetime | None,
    now: datetime,
) -> int:
    """Compute whole elapsed wall-clock seconds from start to end or now."""
    if start_time is None or status == SessionStatus.SCHEDULED:
        return 0
    end_ref = ensure_utc(end_time) if end_time is not None else ensure_utc(now)
    elapsed = int((end_ref - ensure_utc(start_time)).total_seconds())
    return max(0, elapsed)


def plan_start(status: SessionStatus, now: datetime) -> TransitionPlan:
    """Validate and plan transitioning a scheduled session to active."""
    if status != SessionStatus.SCHEDULED:
        raise TransitionError(
            code="invalid_transition",
            current_status=status,
            message=f"Cannot start a session in '{status.value}' status.",
        )
    return TransitionPlan(
        new_status=SessionStatus.ACTIVE,
        start_time=ensure_utc(now),
    )


def plan_pause(
    status: SessionStatus,
    existing_start_time: datetime | None,
    pause_count: int,
    reason: str,
    now: datetime,
) -> TransitionPlan:
    """Validate and plan pausing an active session, marking interrupted on the 4th pause."""
    if status != SessionStatus.ACTIVE or existing_start_time is None:
        raise TransitionError(
            code="invalid_transition",
            current_status=status,
            message=f"Only active sessions can be paused (current status: '{status.value}').",
        )
    clean_reason = reason.strip()
    if not clean_reason:
        raise ValueError("Interruption reason must not be blank.")

    utc_now = ensure_utc(now)
    next_pause_count = pause_count + 1
    if next_pause_count > MAX_RESUMABLE_PAUSES:
        return TransitionPlan(
            new_status=SessionStatus.INTERRUPTED,
            start_time=ensure_utc(existing_start_time),
            end_time=utc_now,
            add_interruption_reason=clean_reason,
            interruption_time=utc_now,
        )
    return TransitionPlan(
        new_status=SessionStatus.PAUSED,
        start_time=ensure_utc(existing_start_time),
        end_time=None,
        add_interruption_reason=clean_reason,
        interruption_time=utc_now,
    )


def plan_resume(
    status: SessionStatus,
    existing_start_time: datetime | None,
    latest_pause_time: datetime | None,
    scheduled_duration: int,
    now: datetime,
) -> TransitionPlan:
    """Validate and plan resuming a paused session before abandonment."""
    utc_now = ensure_utc(now)
    if is_pause_expired(status, latest_pause_time, scheduled_duration, utc_now):
        raise TransitionError(
            code="pause_expired",
            current_status=SessionStatus.ABANDONED,
            message="Session pause expired and was marked abandoned.",
        )
    if status != SessionStatus.PAUSED or existing_start_time is None:
        raise TransitionError(
            code="invalid_transition",
            current_status=status,
            message=f"Only paused sessions can be resumed (current status: '{status.value}').",
        )
    return TransitionPlan(
        new_status=SessionStatus.ACTIVE,
        start_time=ensure_utc(existing_start_time),
        end_time=None,
    )


def plan_complete(
    status: SessionStatus,
    existing_start_time: datetime | None,
    scheduled_duration: int,
    now: datetime,
) -> TransitionPlan:
    """Validate and plan completing an active session, detecting overdue finishes."""
    if status == SessionStatus.PAUSED:
        raise TransitionError(
            code="invalid_transition",
            current_status=status,
            message="Resume before completing.",
        )
    if status != SessionStatus.ACTIVE or existing_start_time is None:
        raise TransitionError(
            code="invalid_transition",
            current_status=status,
            message=f"Only active sessions can be completed (current status: '{status.value}').",
        )

    utc_now = ensure_utc(now)
    start_utc = ensure_utc(existing_start_time)
    deadline = compute_deadline(start_utc, scheduled_duration)
    outcome = SessionStatus.COMPLETED if utc_now <= deadline else SessionStatus.OVERDUE
    return TransitionPlan(
        new_status=outcome,
        start_time=start_utc,
        end_time=utc_now,
    )


def calculate_history_summary(rows: Iterable[tuple[SessionStatus, int]]) -> SummaryStats:
    """Compute aggregate statistics exclusively across terminal sessions."""
    counts = {
        SessionStatus.COMPLETED: 0,
        SessionStatus.OVERDUE: 0,
        SessionStatus.INTERRUPTED: 0,
        SessionStatus.ABANDONED: 0,
    }
    total = 0
    total_pauses = 0

    for status, pause_count in rows:
        if status not in TERMINAL_STATUSES:
            continue
        total += 1
        counts[status] += 1
        total_pauses += pause_count

    finished_count = counts[SessionStatus.COMPLETED] + counts[SessionStatus.OVERDUE]
    completion_ratio = (finished_count / total) if total > 0 else 0.0

    return SummaryStats(
        total=total,
        completed=counts[SessionStatus.COMPLETED],
        overdue=counts[SessionStatus.OVERDUE],
        interrupted=counts[SessionStatus.INTERRUPTED],
        abandoned=counts[SessionStatus.ABANDONED],
        total_pauses=total_pauses,
        completion_ratio=completion_ratio,
    )
