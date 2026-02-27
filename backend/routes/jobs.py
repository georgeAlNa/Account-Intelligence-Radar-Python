"""Job endpoints — create, poll, and download reports."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse

from backend.dependencies import (
    get_company_pipeline,
    get_geography_pipeline,
    get_job_manager,
)
from backend.models.enums import JobMode, JobStatusEnum
from backend.models.reports import CompanyReport
from backend.models.requests import JobRequest
from backend.services.markdown_renderer import MarkdownRenderer
from backend.utils import get_logger

router = APIRouter(prefix="/api", tags=["jobs"])
log = get_logger(__name__)

_renderer = MarkdownRenderer()


# ── Background task wrapper ──────────────────────────────────────

def _run_pipeline_sync(job_id: str, request: JobRequest) -> None:
    """Executed in a background thread via FastAPI BackgroundTasks."""
    jobs = get_job_manager()
    try:
        jobs.set_running(job_id)

        if request.mode == JobMode.COMPANY:
            result = get_company_pipeline().run(
                job_id=job_id,
                company_name=request.company_name or "Unknown",
                objective=request.objective_prompt,
            )
        else:
            result = get_geography_pipeline().run(
                job_id=job_id,
                city=request.city or "",
                country=request.country or "",
                sector_keywords=request.sector_keywords or "",
                objective=request.objective_prompt,
                top_n=request.top_n,
            )

        jobs.set_result(job_id, result)
    except Exception as exc:
        log.exception("Pipeline error for job %s", job_id)
        jobs.set_error(job_id, str(exc)[:500])


# ── Endpoints ────────────────────────────────────────────────────

@router.post("/jobs")
async def create_job(request: JobRequest, background_tasks: BackgroundTasks):
    """Accepts a job request, enqueues background work, returns job_id."""
    if request.mode == JobMode.COMPANY and not request.company_name:
        raise HTTPException(400, "company_name is required for company mode.")
    if request.mode == JobMode.GEOGRAPHY and not (request.city or request.country):
        raise HTTPException(400, "city or country is required for geography mode.")

    jobs = get_job_manager()
    job_id = jobs.create_job(request.mode)
    background_tasks.add_task(_run_pipeline_sync, job_id, request)
    return {"job_id": job_id, "status": "queued"}


@router.get("/jobs/{job_id}")
async def get_job_status(job_id: str):
    """Poll job status. Returns full progress log and result when done."""
    job = get_job_manager().get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found.")
    return job.model_dump()


@router.get("/jobs/{job_id}/download/{fmt}")
async def download_report(job_id: str, fmt: str):
    """Download the completed report as JSON or Markdown."""
    job = get_job_manager().get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found.")
    if job.status != JobStatusEnum.COMPLETED or not job.result:
        raise HTTPException(400, "Job not completed yet.")

    if fmt == "json":
        return JSONResponse(
            content=job.result.model_dump(),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=report_{job_id}.json"},
        )
    elif fmt == "md":
        if isinstance(job.result, CompanyReport):
            md = _renderer.render_company(job.result)
        else:
            md = _renderer.render_geography(job.result)
        return JSONResponse(
            content={"markdown": md},
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=report_{job_id}.md"},
        )
    else:
        raise HTTPException(400, "Format must be 'json' or 'md'.")
