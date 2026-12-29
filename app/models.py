"""SQLAlchemy ORM mappings for sessions and interruptions."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    Text,
    TypeDecorator,
    TIMESTAMP,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from app.domain import SessionStatus


class UTCDateTime(TypeDecorator):
    """Store UTC timestamps consistently and restore UTC tzinfo on read."""

    impl = TIMESTAMP
    cache_ok = True

    def process_bind_param(self, value: datetime | str | None, dialect) -> datetime | None:
        if value is None:
            return None
        if isinstance(value, str):
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        else:
            parsed = value
        if parsed.tzinfo is None:
            return parsed
        return parsed.astimezone(timezone.utc).replace(tzinfo=None)

    def process_result_value(self, value: datetime | str | None, dialect) -> datetime | None:
        if value is None:
            return None
        if isinstance(value, str):
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        else:
            parsed = value
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""


_VALID_STATUS_LIST = ",".join(f"'{status.value}'" for status in SessionStatus)


class WorkSession(Base):
    """Persistent representation of a scheduled, active, paused, or finished session."""

    __tablename__ = "sessions"
    __table_args__ = (
        CheckConstraint(
            f"status IN ({_VALID_STATUS_LIST})",
            name="ck_sessions_status",
        ),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    goal: Mapped[str | None] = mapped_column(Text, nullable=True)
    scheduled_duration: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time: Mapped[datetime | None] = mapped_column(UTCDateTime, nullable=True)
    end_time: Mapped[datetime | None] = mapped_column(UTCDateTime, nullable=True)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default=SessionStatus.SCHEDULED.value,
        server_default=text(f"'{SessionStatus.SCHEDULED.value}'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=text("CURRENT_TIMESTAMP"),
    )

    interruptions: Mapped[list[Interruption]] = relationship(
        "Interruption",
        back_populates="session",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Interruption.pause_time, Interruption.id",
    )


class Interruption(Base):
    """Persistent pause/interruption log associated with a work session."""

    __tablename__ = "interruptions"
    __table_args__ = (
        Index("ix_interruptions_session_id_pause_time", "session_id", "pause_time"),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
    )
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    pause_time: Mapped[datetime] = mapped_column(
        UTCDateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=text("CURRENT_TIMESTAMP"),
    )

    session: Mapped[WorkSession] = relationship("WorkSession", back_populates="interruptions")
