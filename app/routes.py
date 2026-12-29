"""FastAPI routes exposing the six Deep Work Session Tracker operations."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session as DBSession

from app import service
from app.db import get_clock, get_db
from app.schemas import ErrorResponse, History, PauseRequest, Session, SessionCreate

router = APIRouter(prefix="/sessions", tags=["sessions"])

SessionIdPath = Annotated[
    int,
    Path(ge=1, description="Positive integer identifier of the work session."),
]

_COMMON_WRITE_RESPONSES = {
    404: {"model": ErrorResponse, "description": "Session not found"},
    409: {"model": ErrorResponse, "description": "Invalid lifecycle transition or expired pause"},
    500: {"model": ErrorResponse, "description": "Unexpected server error"},
    503: {"model": ErrorResponse, "description": "SQLite database busy"},
}


@router.post(
    "/",
    operation_id="create_session",
    response_model=Session,
    status_code=status.HTTP_201_CREATED,
    summary="Schedule a new work session",
    responses={
        500: _COMMON_WRITE_RESPONSES[500],
        503: _COMMON_WRITE_RESPONSES[503],
    },
)
def create_session(
    payload: SessionCreate,
    db: Annotated[DBSession, Depends(get_db)],
    clock: Annotated[Callable[[], datetime], Depends(get_clock)],
) -> Session:
    """Create a scheduled work session ready to be started manually."""
    view = service.create_session(
        db,
        clock,
        title=payload.title,
        goal=payload.goal,
        duration=payload.duration,
    )
    return Session.from_view(view)


@router.patch(
    "/{session_id}/start",
    operation_id="start_session",
    response_model=Session,
    status_code=status.HTTP_200_OK,
    summary="Start a scheduled session",
    responses=_COMMON_WRITE_RESPONSES,
)
def start_session(
    session_id: SessionIdPath,
    db: Annotated[DBSession, Depends(get_db)],
    clock: Annotated[Callable[[], datetime], Depends(get_clock)],
) -> Session:
    """Transition a scheduled session to active and record its start time."""
    view = service.start_session(db, clock, session_id=session_id)
    return Session.from_view(view)


@router.patch(
    "/{session_id}/pause",
    operation_id="pause_session",
    response_model=Session,
    status_code=status.HTTP_200_OK,
    summary="Pause an active session",
    responses=_COMMON_WRITE_RESPONSES,
)
def pause_session(
    session_id: SessionIdPath,
    payload: PauseRequest,
    db: Annotated[DBSession, Depends(get_db)],
    clock: Annotated[Callable[[], datetime], Depends(get_clock)],
) -> Session:
    """Record an interruption reason and pause, or mark interrupted on the 4th pause."""
    view = service.pause_session(
        db,
        clock,
        session_id=session_id,
        reason=payload.reason,
    )
    return Session.from_view(view)


@router.patch(
    "/{session_id}/resume",
    operation_id="resume_session",
    response_model=Session,
    status_code=status.HTTP_200_OK,
    summary="Resume a paused session",
    responses=_COMMON_WRITE_RESPONSES,
)
def resume_session(
    session_id: SessionIdPath,
    db: Annotated[DBSession, Depends(get_db)],
    clock: Annotated[Callable[[], datetime], Depends(get_clock)],
) -> Session:
    """Resume a paused session unless its abandonment timeout has elapsed."""
    view = service.resume_session(db, clock, session_id=session_id)
    return Session.from_view(view)


@router.patch(
    "/{session_id}/complete",
    operation_id="complete_session",
    response_model=Session,
    status_code=status.HTTP_200_OK,
    summary="Complete an active session",
    responses=_COMMON_WRITE_RESPONSES,
)
def complete_session(
    session_id: SessionIdPath,
    db: Annotated[DBSession, Depends(get_db)],
    clock: Annotated[Callable[[], datetime], Depends(get_clock)],
) -> Session:
    """Mark an active session completed or overdue relative to the 10% grace deadline."""
    view = service.complete_session(db, clock, session_id=session_id)
    return Session.from_view(view)


@router.get(
    "/history",
    operation_id="get_session_history",
    response_model=History,
    status_code=status.HTTP_200_OK,
    summary="Get session history and summary stats",
    responses={
        500: _COMMON_WRITE_RESPONSES[500],
        503: _COMMON_WRITE_RESPONSES[503],
    },
)
def get_session_history(
    db: Annotated[DBSession, Depends(get_db)],
    clock: Annotated[Callable[[], datetime], Depends(get_clock)],
    include_open: Annotated[
        bool,
        Query(description="Include scheduled, active, and paused sessions in items."),
    ] = False,
) -> History:
    """Return past sessions (and optionally open sessions) plus terminal-only summary metrics."""
    view = service.get_history(db, clock, include_open=include_open)
    return History.from_view(view)
