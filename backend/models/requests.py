"""Request models accepted by the API."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from backend.models.enums import JobMode


class JobRequest(BaseModel):
    """Input payload accepted by POST /api/jobs."""

    mode: JobMode
    company_name: Optional[str] = Field(
        None, description="Company name (required for company mode)"
    )
    city: Optional[str] = Field(None, description="City (for geography mode)")
    country: Optional[str] = Field(None, description="Country (for geography mode)")
    sector_keywords: Optional[str] = Field(
        None, description="Comma-separated sector keywords"
    )
    objective_prompt: str = Field(
        default=(
            "Extract headquarters, business units, core products, target industries, "
            "key executives, and recent strategic initiatives. Return structured JSON."
        ),
        description="Objective prompt guiding the extraction",
    )
    top_n: int = Field(
        default=5, ge=1, le=20, description="Number of top companies (geography mode)"
    )
