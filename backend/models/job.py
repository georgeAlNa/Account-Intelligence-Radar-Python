"""Job tracking models — progress and response."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from backend.models.enums import JobMode, JobStatusEnum
from backend.models.reports import CompanyReport, GeographyReport


class ProgressEntry(BaseModel):
    timestamp: str = ""
    message: str = ""


class JobResponse(BaseModel):
    """Returned by GET /api/jobs/{job_id}."""

    job_id: str
    mode: JobMode
    status: JobStatusEnum = JobStatusEnum.QUEUED
    progress: list[ProgressEntry] = Field(default_factory=list)
    result: Optional[CompanyReport | GeographyReport] = None
    error: Optional[str] = None
    created_at: str = ""
    completed_at: Optional[str] = None
