"""
FastAPI application — app factory with CORS, routers, and static frontend.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.routes import health, jobs

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


def create_app() -> FastAPI:
    """Build and return the configured FastAPI application."""
    application = FastAPI(
        title="Account Intelligence Radar",
        description="Turn a company name or geography into an actionable intelligence report.",
        version="1.0.0",
    )

    # CORS — allow local dev
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    application.include_router(health.router)
    application.include_router(jobs.router)

    # Static frontend
    if FRONTEND_DIR.exists():
        application.mount(
            "/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend"
        )

    return application


# Module-level instance for `uvicorn backend.main:app`
app = create_app()
