"""Report models — structured intelligence output."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class ExecutiveInfo(BaseModel):
    name: str = ""
    title: str = ""
    source_url: Optional[str] = None


class StrategicInitiative(BaseModel):
    initiative: str = ""
    description: str = ""
    source_url: Optional[str] = None


class CompanyReport(BaseModel):
    """Structured intelligence report for a single company."""

    company_name: str = ""
    headquarters: str = ""
    industry: str = ""
    business_units: list[str] = Field(default_factory=list)
    products_and_services: list[str] = Field(default_factory=list)
    target_industries: list[str] = Field(default_factory=list)
    executives: list[ExecutiveInfo] = Field(default_factory=list)
    strategic_initiatives: list[StrategicInitiative] = Field(default_factory=list)
    evidence_urls: list[str] = Field(default_factory=list)
    linkedin_search_suggestion: str = ""


class GeographyReport(BaseModel):
    """Report for geography mode — discovered companies + individual reports."""

    query_city: str = ""
    query_country: str = ""
    query_keywords: str = ""
    discovered_companies: list[str] = Field(default_factory=list)
    company_reports: list[CompanyReport] = Field(default_factory=list)
