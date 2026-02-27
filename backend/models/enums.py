"""Shared enumerations for job mode and status."""

from enum import Enum


class JobMode(str, Enum):
    COMPANY = "company"
    GEOGRAPHY = "geography"


class JobStatusEnum(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
