"""Company pipeline — orchestrates the 3-step intelligence flow for a single company."""

from __future__ import annotations

from backend.job_manager import JobManager
from backend.models.reports import CompanyReport
from backend.pipeline.report_builder import ReportBuilder
from backend.services.firecrawl_service import FirecrawlService, FirecrawlExtractionError
from backend.services.llm_service import LLMService
from backend.services.report_persistence import ReportPersistence
from backend.services.serp_service import SearchService, NoResultsError
from backend.utils import get_logger


class CompanyPipeline:
    """Full pipeline for a single company: Discover → Decide → Extract."""

    def __init__(
        self,
        job_manager: JobManager,
        search_service: SearchService,
        llm_service: LLMService,
        firecrawl_service: FirecrawlService,
        report_persistence: ReportPersistence,
    ) -> None:
        self._log = get_logger(self.__class__.__qualname__)
        self._jobs = job_manager
        self._search = search_service
        self._llm = llm_service
        self._firecrawl = firecrawl_service
        self._reports = report_persistence
        self._builder = ReportBuilder()

    def run(self, job_id: str, company_name: str, objective: str) -> CompanyReport:
        """Execute the full company intelligence pipeline."""
        serp_results = self._discover(job_id, company_name, objective)
        if serp_results is None:
            return CompanyReport(company_name=company_name)

        serp_dicts = [r.to_dict() for r in serp_results]

        best_urls = self._decide(job_id, serp_dicts, objective)
        extracted = self._extract(job_id, best_urls, objective)

        report = self._builder.build(company_name, extracted, best_urls)

        self._jobs.update_progress(job_id, "💾 Saving report files…")
        self._reports.save(job_id, report)

        return report

    # ── Pipeline steps ──────────────────────────────────────────

    def _discover(self, job_id, company_name, objective):
        self._jobs.update_progress(job_id, f"🔍 Searching for '{company_name}' via DuckDuckGo…")
        try:
            return self._search.search_company(company_name, objective)
        except NoResultsError:
            self._jobs.update_progress(job_id, "⚠️ No search results found, creating minimal report")
            return None

    def _decide(self, job_id, serp_dicts, objective):
        self._jobs.update_progress(
            job_id, f"🤖 Asking LLM to select best URLs ({len(serp_dicts)} candidates)…"
        )
        best_urls = self._llm.select_best_urls(serp_dicts, objective)
        self._jobs.update_progress(job_id, f"✅ LLM selected {len(best_urls)} URLs for extraction")
        return best_urls

    def _extract(self, job_id, best_urls, objective):
        self._jobs.update_progress(job_id, "📥 Extracting structured data via Firecrawl…")
        try:
            return self._firecrawl.extract_company_data(best_urls, objective)
        except FirecrawlExtractionError as exc:
            self._jobs.update_progress(job_id, f"⚠️ Extraction partial failure: {exc}")
            return {}
