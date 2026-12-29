"""Domain enums and pure business rules for Deep Work Session Tracker."""

from enum import Enum


class SessionStatus(str, Enum):
    """Lifecycle states permitted for a work session."""

    SCHEDULED = "scheduled"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    INTERRUPTED = "interrupted"
    ABANDONED = "abandoned"
    OVERDUE = "overdue"
