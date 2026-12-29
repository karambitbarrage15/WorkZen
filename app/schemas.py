"""Pydantic request, response, and error schemas for the HTTP contract."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, StrictInt, field_validator

from app.domain import SessionStatus
from app.service import HistoryView, SessionView


def _serialize_utc_z(value: datetime) -> str:
    utc_dt = (
        value.replace(tzinfo=timezone.utc)
        if value.tzinfo is None
        else value.astimezone(timezone.utc)
    )
    return utc_dt.isoformat().replace("+00:00", "Z")


UTCDatetime = Annotated[datetime, PlainSerializer(_serialize_utc_z, return_type=str)]


class SessionCreate(BaseModel):
    """Payload to schedule a new deep work session."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(..., min_length=1, description="Short name for the planned session.")
    goal: str | None = Field(
        default=None,
        description="Optional objective to accomplish during the session.",
    )
    duration: Annotated[
        StrictInt,
        Field(ge=1, description="Planned session duration in whole positive minutes."),
    ]

    @field_validator("title")
    @classmethod
    def _validate_nonblank_title(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("Title must not be blank.")
        return trimmed

    @field_validator("goal")
    @classmethod
    def _normalize_optional_goal(cls, value: str | None) -> str | None:
        if value is None:
            return None
        trimmed = value.strip()
        return trimmed if trimmed else None


class PauseRequest(BaseModel):
    """Payload required when pausing an active session."""

    model_config = ConfigDict(extra="forbid")

    reason: str = Field(
        ...,
        min_length=1,
        description="Nonblank explanation for the interruption.",
    )

    @field_validator("reason")
    @classmethod
    def _validate_nonblank_reason(cls, value: str) -> str:
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("Reason must not be blank.")
        return trimmed


class Session(BaseModel):
    """Canonical representation of a deep work session returned by the API."""

    id: int
    title: str
    goal: str | None
    scheduled_duration: int
    status: SessionStatus
    created_at: UTCDatetime
    start_time: UTCDatetime | None
    end_time: UTCDatetime | None
    pause_count: int
    elapsed_seconds: int
    abandon_at: UTCDatetime | None

    @classmethod
    def from_view(cls, view: SessionView) -> Session:
        return cls(
            id=view.id,
            title=view.title,
            goal=view.goal,
            scheduled_duration=view.scheduled_duration,
            status=view.status,
            created_at=view.created_at,
            start_time=view.start_time,
            end_time=view.end_time,
            pause_count=view.pause_count,
            elapsed_seconds=view.elapsed_seconds,
            abandon_at=view.abandon_at,
        )


class HistorySummary(BaseModel):
    """Aggregate metrics calculated across terminal sessions only."""

    total: int
    completed: int
    overdue: int
    interrupted: int
    abandoned: int
    total_pauses: int
    completion_ratio: float


class History(BaseModel):
    """Session list paired with productivity summary metrics."""

    items: list[Session]
    summary: HistorySummary

    @classmethod
    def from_view(cls, view: HistoryView) -> History:
        return cls(
            items=[Session.from_view(item) for item in view.items],
            summary=HistorySummary(
                total=view.summary.total,
                completed=view.summary.completed,
                overdue=view.summary.overdue,
                interrupted=view.summary.interrupted,
                abandoned=view.summary.abandoned,
                total_pauses=view.summary.total_pauses,
                completion_ratio=view.summary.completion_ratio,
            ),
        )


class ErrorDetail(BaseModel):
    """Structured error body embedded under `detail`."""

    code: str
    status: SessionStatus | None = None
    message: str


class ErrorResponse(BaseModel):
    """Standard application error response envelope."""

    detail: ErrorDetail
