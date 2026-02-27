"""Dependency Injection container — wires services and pipelines."""

from __future__ import annotations

from functools import lru_cache

from backend.config import settings
from backend.job_manager import JobManager
from backend.pipeline.company_pipeline import CompanyPipeline
from backend.pipeline.geography_pipeline import GeographyPipeline
from backend.services.firecrawl_service import FirecrawlService
from backend.services.llm_client import LLMClient
from backend.services.llm_service import LLMService
from backend.services.report_persistence import ReportPersistence
from backend.services.serp_service import SearchService


@lru_cache(maxsize=1)
def get_job_manager() -> JobManager:
    return JobManager()


@lru_cache(maxsize=1)
def get_search_service() -> SearchService:
    return SearchService(settings)


@lru_cache(maxsize=1)
def get_llm_service() -> LLMService:
    client = LLMClient(settings)
    return LLMService(llm_client=client, settings=settings)


@lru_cache(maxsize=1)
def get_firecrawl_service() -> FirecrawlService:
    return FirecrawlService(settings)


@lru_cache(maxsize=1)
def get_report_persistence() -> ReportPersistence:
    return ReportPersistence()


@lru_cache(maxsize=1)
def get_company_pipeline() -> CompanyPipeline:
    return CompanyPipeline(
        job_manager=get_job_manager(),
        search_service=get_search_service(),
        llm_service=get_llm_service(),
        firecrawl_service=get_firecrawl_service(),
        report_persistence=get_report_persistence(),
    )


@lru_cache(maxsize=1)
def get_geography_pipeline() -> GeographyPipeline:
    return GeographyPipeline(
        job_manager=get_job_manager(),
        search_service=get_search_service(),
        llm_service=get_llm_service(),
        company_pipeline=get_company_pipeline(),
        report_persistence=get_report_persistence(),
    )
