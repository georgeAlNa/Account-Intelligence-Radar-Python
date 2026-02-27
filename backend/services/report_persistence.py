"""Report persistence — saving reports to disk."""

from __future__ import annotations

from pathlib import Path

from backend.models.reports import CompanyReport, GeographyReport
from backend.services.markdown_renderer import MarkdownRenderer
from backend.utils import get_logger

log = get_logger(__name__)

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"


class ReportPersistence:
    """Handles saving JSON and Markdown report files to disk."""

    def __init__(self, reports_dir: Path | None = None) -> None:
        self._dir = reports_dir or REPORTS_DIR
        self._renderer = MarkdownRenderer()

    def save(self, job_id: str, report: CompanyReport | GeographyReport) -> tuple[str, str]:
        """Persist JSON and Markdown reports to disk."""
        self._dir.mkdir(parents=True, exist_ok=True)

        if isinstance(report, CompanyReport):
            safe_name = report.company_name.lower().replace(" ", "_")[:40]
            md_content = self._renderer.render_company(report)
        else:
            safe_name = f"geo_{report.query_country.lower().replace(' ', '_')[:20]}"
            md_content = self._renderer.render_geography(report)

        base = f"{safe_name}_{job_id[:8]}"
        json_path = self._dir / f"{base}.json"
        md_path = self._dir / f"{base}.md"

        json_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        md_path.write_text(md_content, encoding="utf-8")

        log.info("Reports saved: %s, %s", json_path.name, md_path.name)
        return str(json_path), str(md_path)
