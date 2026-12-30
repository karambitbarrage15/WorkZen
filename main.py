"""FastAPI entry point and local Uvicorn runner for Deep Work Session Tracker."""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import inspect

from app import service
from app.db import get_clock, get_db
from app.routes import router as sessions_router
from app.schemas import ErrorDetail, ErrorResponse
from app.service import (
    DatabaseBusyError,
    InvalidTransitionAppError,
    SessionNotFoundError,
)

logger = logging.getLogger(__name__)


def _run_startup_reconciliation(fastapi_app: FastAPI) -> None:
    db_dep = fastapi_app.dependency_overrides.get(get_db, get_db)
    clock_dep = fastapi_app.dependency_overrides.get(get_clock, get_clock)
    clock = clock_dep()

    db_gen = db_dep()
    db = next(db_gen)
    try:
        bind = db.get_bind()
        if inspect(bind).has_table("sessions"):
            service.reconcile_expired_pauses(db, clock)
    finally:
        db_gen.close()


@asynccontextmanager
async def lifespan(fastapi_app: FastAPI):
    """Reconcile any pauses that expired while the service was offline."""
    _run_startup_reconciliation(fastapi_app)
    yield


def _error_response(
    status_code: int,
    *,
    code: str,
    message: str,
    session_status=None,
) -> JSONResponse:
    payload = ErrorResponse(
        detail=ErrorDetail(
            code=code,
            status=session_status,
            message=message,
        )
    )
    return JSONResponse(status_code=status_code, content=payload.model_dump(mode="json"))


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    servers = (
        [{"url": "/", "description": "Current deployment"}]
        if os.getenv("VERCEL")
        else [{"url": "http://localhost:8000", "description": "Local development server"}]
    )
    application = FastAPI(
        title="Deep Work Session Tracker API",
        version="1.0.0",
        description=(
            "API for scheduling, running, pausing, resuming, and completing deep work sessions "
            "with interruption tracking and productivity summaries."
        ),
        servers=servers,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Content-Type", "Accept", "Authorization"],
    )

    @application.exception_handler(SessionNotFoundError)
    async def _handle_not_found(_request: Request, exc: SessionNotFoundError) -> JSONResponse:
        return _error_response(
            404,
            code="session_not_found",
            message=str(exc),
        )

    @application.exception_handler(InvalidTransitionAppError)
    async def _handle_conflict(_request: Request, exc: InvalidTransitionAppError) -> JSONResponse:
        return _error_response(
            409,
            code=exc.code,
            session_status=exc.status,
            message=exc.message,
        )

    @application.exception_handler(DatabaseBusyError)
    async def _handle_busy(_request: Request, exc: DatabaseBusyError) -> JSONResponse:
        return _error_response(
            503,
            code="database_busy",
            message=exc.message,
        )

    @application.exception_handler(Exception)
    async def _handle_unexpected(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error while processing request", exc_info=exc)
        return _error_response(
            500,
            code="internal_server_error",
            message="An unexpected internal error occurred.",
        )

    application.include_router(sessions_router)
    return application


app = create_app()


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
