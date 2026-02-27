"""Search service — Discovery layer using DuckDuckGo."""

from __future__ import annotations

from backend.config import Settings
from backend.services.base_service import BaseService
from backend.utils import sanitize


class NoResultsError(Exception):
    """Raised when search returns zero results."""


class SerpResult:
    """Lightweight container for a single search result."""

    def __init__(self, title: str, link: str, snippet: str) -> None:
        self.title = title
        self.link = link
        self.snippet = snippet

    def to_dict(self) -> dict:
        return {"title": self.title, "link": self.link, "snippet": self.snippet}


class SearchService(BaseService):
    """Discovers relevant URLs via DuckDuckGo search."""

    def __init__(self, settings: Settings | None = None) -> None:
        super().__init__(settings)

    # ── Public API ──────────────────────────────────────────────

    def search_company(self, company_name: str, objective: str) -> list[SerpResult]:
        """Search for a specific company with the given objective context."""
        query = f"{company_name} {objective[:80]}"
        return self._run_search(query)

    def search_geography(
        self, city: str, country: str, sector_keywords: str
    ) -> list[SerpResult]:
        """Search for companies in a geography / sector."""
        parts = [p for p in (city, country, sector_keywords) if p]
        parts.append("top companies list")
        return self._run_search(" ".join(parts))

    # ── Internals ───────────────────────────────────────────────

    def _run_search(self, query: str, max_results: int | None = None) -> list[SerpResult]:
        max_results = max_results or self._settings.SERP_MAX_RESULTS
        self._log.info("DuckDuckGo query: %s", sanitize(query))

        try:
            from ddgs import DDGS

            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
        except Exception as exc:
            self._log.error("DuckDuckGo search error: %s", sanitize(str(exc)))
            raise

        if not results:
            raise NoResultsError(f"No search results found for query: {query}")

        parsed: list[SerpResult] = []
        for item in results:
            parsed.append(
                SerpResult(
                    title=item.get("title", ""),
                    link=item.get("href", item.get("link", "")),
                    snippet=item.get("body", item.get("snippet", "")),
                )
            )

        self._log.info("DuckDuckGo returned %d results", len(parsed))
        return parsed
