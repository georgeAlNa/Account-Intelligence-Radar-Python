"""Firecrawl service — Acquisition & Extraction layer."""

from __future__ import annotations

from typing import Any

from firecrawl import Firecrawl

from backend.config import Settings
from backend.services.base_service import BaseService
from backend.utils import sanitize


class FirecrawlExtractionError(Exception):
    """Raised when extraction fails or returns no data."""


class FirecrawlService(BaseService):
    """Crawls URLs and extracts structured data using Firecrawl Extract API."""

    EXTRACTION_SCHEMA: dict = {
        "type": "object",
        "properties": {
            "company_name": {"type": "string", "description": "Official company name"},
            "headquarters": {"type": "string", "description": "HQ location (city, country)"},
            "industry": {"type": "string", "description": "Primary industry"},
            "business_units": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Business units or divisions",
            },
            "products_and_services": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Core products and services",
            },
            "target_industries": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Industries the company targets",
            },
            "executives": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "title": {"type": "string"},
                    },
                },
                "description": "Key executives from official public sources only",
            },
            "strategic_initiatives": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "initiative": {"type": "string"},
                        "description": {"type": "string"},
                    },
                },
                "description": "Recent strategic initiatives",
            },
        },
        "required": ["company_name"],
    }

    def __init__(self, settings: Settings | None = None) -> None:
        super().__init__(settings)

    # ── Public API ──────────────────────────────────────────────

    def extract_company_data(self, urls: list[str], objective: str) -> dict[str, Any]:
        """Extract structured company intelligence from the given URLs."""
        if not urls:
            raise FirecrawlExtractionError("No URLs provided for extraction.")

        self._log.info("Firecrawl extracting from %d URLs", len(urls))
        client = Firecrawl(api_key=self._settings.FIRECRAWL_API_KEY)

        prompt = (
            f"{objective}\n\n"
            "Focus on: company identifiers, business units, products/services, "
            "target industries, key executives (from official public sources only, NOT LinkedIn), "
            "and recent strategic initiatives (transformation, ERP, AI, supply chain, data platforms, "
            "investments, expansions). Return all available information."
        )

        try:
            result = client.extract(
                urls=urls, prompt=prompt, schema=self.EXTRACTION_SCHEMA,
            )
        except Exception as exc:
            self._log.error("Firecrawl extraction error: %s", sanitize(str(exc)))
            raise FirecrawlExtractionError(
                f"Data extraction failed: {str(exc)[:200]}"
            ) from exc

        return self._parse_result(result)

    # ── Internals ───────────────────────────────────────────────

    def _parse_result(self, result: Any) -> dict:
        if result and hasattr(result, "data") and result.data:
            data = result.data
            if isinstance(data, list) and len(data) > 0:
                return data[0] if isinstance(data[0], dict) else {}
            if isinstance(data, dict):
                return data
            self._log.warning("Firecrawl returned unexpected data type: %s", type(data))
            return {}
        self._log.warning("Firecrawl returned empty data")
        return {}
