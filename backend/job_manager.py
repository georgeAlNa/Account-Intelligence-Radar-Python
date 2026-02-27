"""Job Manager — thread-safe in-memory job store."""

from __future__ import annotations

import threading
import uuid
from typing import Optional

from backend.models.enums import JobMode, JobStatusEnum
from backend.models.job import JobResponse, ProgressEntry
from backend.models.reports import CompanyReport, GeographyReport
from backend.utils import get_logger, now_iso


class JobManager:
    """Encapsulates the job store with thread-safe access."""

    def __init__(self) -> None:
        self._log = get_logger(self.__class__.__qualname__)
        self._lock = threading.Lock()
        self._jobs: dict[str, JobResponse] = {}

    def create_job(self, mode: JobMode) -> str:
        """Create a new job entry and return its ID."""
        job_id = uuid.uuid4().hex[:12]
        job = JobResponse(
            job_id=job_id,
            mode=mode,
            status=JobStatusEnum.QUEUED,
            created_at=now_iso(),
        )
        with self._lock:
            self._jobs[job_id] = job
        self._log.info("Job created: %s (mode=%s)", job_id, mode.value)
        return job_id

    def get_job(self, job_id: str) -> Optional[JobResponse]:
        with self._lock:
            return self._jobs.get(job_id)

    def update_progress(
        self, job_id: str, message: str, status: JobStatusEnum | None = None
    ) -> None:
        """Append a progress message and optionally change status."""
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.progress.append(ProgressEntry(timestamp=now_iso(), message=message))
            if status:
                job.status = status
        self._log.info("[%s] %s", job_id, message)

    def set_running(self, job_id: str) -> None:
        self.update_progress(job_id, "Pipeline started", JobStatusEnum.RUNNING)

    def set_result(self, job_id: str, result: CompanyReport | GeographyReport) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.result = result
            job.status = JobStatusEnum.COMPLETED
            job.completed_at = now_iso()
            job.progress.append(
                ProgressEntry(timestamp=now_iso(), message="✅ Report completed")
            )
        self._log.info("[%s] Job completed", job_id)

    def set_error(self, job_id: str, error: str) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.error = error
            job.status = JobStatusEnum.FAILED
            job.completed_at = now_iso()
            job.progress.append(
                ProgressEntry(timestamp=now_iso(), message=f"❌ {error}")
            )
        self._log.error("[%s] Job failed: %s", job_id, error)


# Module-level singleton for backward compatibility
job_manager = JobManager()
