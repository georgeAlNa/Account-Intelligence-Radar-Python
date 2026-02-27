"""Geography pipeline — discover companies in a region, then run company pipeline for each."""

from __future__ import annotations

from backend.job_manager import JobManager
from backend.models.reports import CompanyReport, GeographyReport
from backend.pipeline.company_pipeline import CompanyPipeline
from backend.services.llm_service import LLMService
from backend.services.report_persistence import ReportPersistence
from backend.services.serp_service import SearchService, NoResultsError
from backend.utils import get_logger


class GeographyPipeline:
    """Full pipeline for geography mode: discover companies → run each."""

    def __init__(
        self,
        job_manager: JobManager,
        search_service: SearchService,
        llm_service: LLMService,
        company_pipeline: CompanyPipeline,
        report_persistence: ReportPersistence,
    ) -> None:
        self._log = get_logger(self.__class__.__qualname__)
        self._jobs = job_manager
        self._search = search_service
        self._llm = llm_service
        self._company_pipeline = company_pipeline
        self._reports = report_persistence

    def run(
        self,
        job_id: str,
        city: str,
        country: str,
        sector_keywords: str,
        objective: str,
        top_n: int,
    ) -> GeographyReport:
        """Execute the full geography intelligence pipeline."""
        company_names = self._discover_companies(job_id, city, country, sector_keywords, top_n)
        if company_names is None:
            return GeographyReport(
                query_city=city, query_country=country, query_keywords=sector_keywords,
            )

        company_reports = self._process_companies(job_id, company_names, objective)

        geo_report = GeographyReport(
            query_city=city,
            query_country=country,
            query_keywords=sector_keywords,
            discovered_companies=company_names,
            company_reports=company_reports,
        )

        self._jobs.update_progress(job_id, "💾 Saving geography report files…")
        self._reports.save(job_id, geo_report)
        return geo_report

    # ── Pipeline steps ──────────────────────────────────────────

    def _discover_companies(self, job_id, city, country, sector_keywords, top_n):
        self._jobs.update_progress(job_id, f"🌍 Searching for companies in {city}, {country}…")
        try:
            serp_results = self._search.search_geography(city, country, sector_keywords)
        except NoResultsError:
            self._jobs.update_progress(job_id, "⚠️ No search results found for this region")
            return None

        serp_dicts = [r.to_dict() for r in serp_results]
        self._jobs.update_progress(job_id, "🤖 Extracting company names from search results…")
        names = self._llm.extract_companies_from_text(serp_dicts, city, country, sector_keywords)
        names = names[:top_n]
        self._jobs.update_progress(
            job_id, f"✅ Found {len(names)} companies: {', '.join(names)}"
        )
        return names

    def _process_companies(self, job_id, company_names, objective):
        reports: list[CompanyReport] = []
        for i, name in enumerate(company_names, 1):
            self._jobs.update_progress(
                job_id, f"📊 Processing company {i}/{len(company_names)}: {name}"
            )
            try:
                cr = self._company_pipeline.run(job_id, name, objective)
                reports.append(cr)
            except Exception as exc:
                self._log.error("Failed to process company '%s': %s", name, exc)
                self._jobs.update_progress(
                    job_id, f"⚠️ Failed to process '{name}': {str(exc)[:100]}"
                )
                reports.append(CompanyReport(company_name=name))
        return reports
