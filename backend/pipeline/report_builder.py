"""ReportBuilder — maps raw extraction dicts to CompanyReport models."""

from __future__ import annotations

from backend.models.reports import CompanyReport, ExecutiveInfo, StrategicInitiative


class ReportBuilder:
    """Constructs CompanyReport instances from raw extraction data."""

    def build(
        self,
        company_name: str,
        extracted: dict,
        evidence_urls: list[str],
    ) -> CompanyReport:
        executives = [
            ExecutiveInfo(name=ex.get("name", ""), title=ex.get("title", ""))
            for ex in extracted.get("executives", [])
            if isinstance(ex, dict)
        ]

        initiatives = [
            StrategicInitiative(
                initiative=si.get("initiative", ""),
                description=si.get("description", ""),
            )
            for si in extracted.get("strategic_initiatives", [])
            if isinstance(si, dict)
        ]

        linkedin_query = (
            f'site:linkedin.com/in "{company_name}" '
            f'("{extracted.get("industry", "")}" OR "executive" OR "director")'
        )

        return CompanyReport(
            company_name=extracted.get("company_name", company_name),
            headquarters=extracted.get("headquarters", ""),
            industry=extracted.get("industry", ""),
            business_units=extracted.get("business_units", []),
            products_and_services=extracted.get("products_and_services", []),
            target_industries=extracted.get("target_industries", []),
            executives=executives,
            strategic_initiatives=initiatives,
            evidence_urls=evidence_urls,
            linkedin_search_suggestion=linkedin_query,
        )
