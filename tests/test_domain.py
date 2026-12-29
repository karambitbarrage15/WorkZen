"""Unit tests for pure domain lifecycle, timing, and summary calculations."""

from datetime import datetime, timezone

import pytest

from app.domain import (
    SessionStatus,
    TransitionError,
    calculate_history_summary,
    compute_abandon_at,
    compute_deadline,
    compute_elapsed_seconds,
    is_pause_expired,
    plan_complete,
    plan_pause,
    plan_resume,
    plan_start,
    reconcile_pause_expiry,
)


def utc(hour: int, minute: int = 0, second: int = 0, day: int = 18) -> datetime:
    return datetime(2026, 4, day, hour, minute, second, tzinfo=timezone.utc)


def test_deadline_and_abandon_timestamps() -> None:
    start = utc(9, 0, 0)
    assert compute_deadline(start, 50) == utc(9, 55, 0)
    pause_time = utc(9, 10, 0)
    assert compute_abandon_at(pause_time, 50) == utc(10, 0, 0)


def test_complete_deadline_boundaries() -> None:
    start = utc(9, 0, 0)
    on_boundary = plan_complete(SessionStatus.ACTIVE, start, 50, utc(9, 55, 0))
    one_second_late = plan_complete(SessionStatus.ACTIVE, start, 50, utc(9, 55, 1))
    ten_minutes_late = plan_complete(SessionStatus.ACTIVE, start, 50, utc(10, 0, 0))

    assert on_boundary.new_status == SessionStatus.COMPLETED
    assert one_second_late.new_status == SessionStatus.OVERDUE
    assert ten_minutes_late.new_status == SessionStatus.OVERDUE


def test_pause_threshold_three_resumable_fourth_interrupted() -> None:
    start = utc(9, 0, 0)
    for count in (0, 1, 2):
        plan = plan_pause(SessionStatus.ACTIVE, start, count, f"Reason {count + 1}", utc(9, 5 + count))
        assert plan.new_status == SessionStatus.PAUSED
        assert plan.end_time is None
        assert plan.add_interruption_reason == f"Reason {count + 1}"

    fourth = plan_pause(SessionStatus.ACTIVE, start, 3, "Fourth pause", utc(9, 20))
    assert fourth.new_status == SessionStatus.INTERRUPTED
    assert fourth.end_time == utc(9, 20)
    assert fourth.add_interruption_reason == "Fourth pause"


def test_pause_expiry_boundaries() -> None:
    pause_time = utc(9, 10, 0)
    assert not is_pause_expired(SessionStatus.PAUSED, pause_time, 50, utc(9, 59, 59))
    assert is_pause_expired(SessionStatus.PAUSED, pause_time, 50, utc(10, 0, 0))

    eff_status, eff_end, abandon_at = reconcile_pause_expiry(
        SessionStatus.PAUSED, None, pause_time, 50, utc(9, 59, 59)
    )
    assert eff_status == SessionStatus.PAUSED
    assert eff_end is None
    assert abandon_at == utc(10, 0, 0)

    exp_status, exp_end, exp_abandon_at = reconcile_pause_expiry(
        SessionStatus.PAUSED, None, pause_time, 50, utc(10, 5, 0)
    )
    assert exp_status == SessionStatus.ABANDONED
    assert exp_end == utc(10, 0, 0)
    assert exp_abandon_at is None


def test_illegal_transitions_raise_transition_error() -> None:
    with pytest.raises(TransitionError) as exc:
        plan_pause(SessionStatus.SCHEDULED, None, 0, "Not started", utc(9, 0))
    assert exc.value.current_status == SessionStatus.SCHEDULED

    with pytest.raises(TransitionError):
        plan_start(SessionStatus.ACTIVE, utc(9, 1))

    with pytest.raises(TransitionError):
        plan_resume(SessionStatus.ACTIVE, utc(9, 0), None, 50, utc(9, 2))

    with pytest.raises(TransitionError) as complete_paused:
        plan_complete(SessionStatus.PAUSED, utc(9, 0), 50, utc(9, 15))
    assert complete_paused.value.message == "Resume before completing."

    with pytest.raises(TransitionError):
        plan_resume(SessionStatus.PAUSED, utc(9, 0), utc(9, 10), 50, utc(10, 0))


def test_elapsed_seconds_and_summary_calculation() -> None:
    assert compute_elapsed_seconds(SessionStatus.SCHEDULED, None, None, utc(9, 5)) == 0
    assert compute_elapsed_seconds(SessionStatus.ACTIVE, utc(9, 0), None, utc(9, 10)) == 600
    assert compute_elapsed_seconds(SessionStatus.COMPLETED, utc(9, 0), utc(9, 50), utc(12, 0)) == 3000

    empty = calculate_history_summary([])
    assert empty.total == 0
    assert empty.completion_ratio == 0.0

    stats = calculate_history_summary(
        [
            (SessionStatus.SCHEDULED, 0),
            (SessionStatus.ACTIVE, 1),
            (SessionStatus.PAUSED, 2),
            (SessionStatus.COMPLETED, 2),
            (SessionStatus.OVERDUE, 0),
            (SessionStatus.INTERRUPTED, 4),
            (SessionStatus.ABANDONED, 1),
        ]
    )
    assert stats.total == 4
    assert stats.completed == 1
    assert stats.overdue == 1
    assert stats.interrupted == 1
    assert stats.abandoned == 1
    assert stats.total_pauses == 7
    assert stats.completion_ratio == 0.5
