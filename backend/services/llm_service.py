"""LLM service — business-level intelligence analysis using DeepSeek."""

from __future__ import annotations

import json
import re

from backend.config import Settings
from backend.services.base_service import BaseService
from backend.services.llm_client import LLMClient


class LLMService(BaseService):
    """Uses an LLM to select URLs and extract company names."""

    def __init__(
        self, llm_client: LLMClient | None = None, settings: Settings | None = None
    ) -> None:
        super().__init__(settings)
        self._client = llm_client or LLMClient(self._settings)

    # ── Public API ──────────────────────────────────────────────

    def select_best_urls(
        self, serp_results: list[dict], objective: str, max_urls: int | None = None
    ) -> list[str]:
        """Ask LLM to pick the most relevant URLs from SERP results."""
        max_urls = max_urls or self._settings.MAX_URLS_TO_EXTRACT

        system_prompt = (
            "You are a business intelligence analyst. You will receive a list of search results "
            "and a business objective. Select the most relevant URLs that will contain useful "
            "information for the objective. Return ONLY a JSON array of URL strings, nothing else. "
            "Do NOT include LinkedIn URLs. Do NOT include paywalled or login-required pages if apparent."
        )

        serp_text = json.dumps(serp_results, indent=2, ensure_ascii=False)
        user_prompt = (
            f"Objective: {objective}\n\n"
            f"Select up to {max_urls} best URLs from these search results:\n\n{serp_text}\n\n"
            f"Return ONLY a JSON array of URL strings."
        )

        raw = self._client.call(system_prompt, user_prompt)
        return self._parse_url_list(raw, serp_results)

    def extract_companies_from_text(
        self, serp_results: list[dict], city: str, country: str, keywords: str
    ) -> list[str]:
        """Ask LLM to extract company names from geography search results."""
        system_prompt = (
            "You are a business intelligence analyst. From the given search results about companies "
            "in a specific region and sector, extract a list of real company names. "
            "Return ONLY a JSON array of company name strings. Do not include generic terms."
        )

        serp_text = json.dumps(serp_results, indent=2, ensure_ascii=False)
        user_prompt = (
            f"Region: {city}, {country}\n"
            f"Sector keywords: {keywords}\n\n"
            f"Extract company names from these search results:\n\n{serp_text}\n\n"
            f"Return ONLY a JSON array of company name strings."
        )

        raw = self._client.call(system_prompt, user_prompt)
        return self._parse_company_list(raw)

    # ── Parsing helpers ─────────────────────────────────────────

    def _parse_url_list(self, raw: str, serp_results: list[dict]) -> list[str]:
        """Parse LLM response into a list of URLs with fallback."""
        try:
            match = re.search(r"\[.*?\]", raw, re.DOTALL)
            if match:
                urls = json.loads(match.group())
                if isinstance(urls, list) and all(isinstance(u, str) for u in urls):
                    return [u for u in urls if u.startswith("http")]
        except (json.JSONDecodeError, ValueError):
            pass

        self._log.warning("LLM returned non-JSON response for URL selection, using regex fallback")
        url_pattern = re.compile(r'https?://[^\s\'"<>\]]+')
        found = url_pattern.findall(raw)
        if found:
            return found[: self._settings.MAX_URLS_TO_EXTRACT]

        self._log.warning("Could not parse URLs from LLM, falling back to top SERP results")
        return [
            r["link"]
            for r in serp_results[: self._settings.MAX_URLS_TO_EXTRACT]
            if r.get("link")
        ]

    def _parse_company_list(self, raw: str) -> list[str]:
        """Parse LLM response into a list of company names."""
        try:
            match = re.search(r"\[.*?\]", raw, re.DOTALL)
            if match:
                companies = json.loads(match.group())
                if isinstance(companies, list):
                    return [str(c).strip() for c in companies if c]
        except (json.JSONDecodeError, ValueError):
            pass

        self._log.warning("Could not parse company list from LLM, using line-split fallback")
        lines = [line.strip().strip("-•*").strip() for line in raw.split("\n") if line.strip()]
        return [
            ln for ln in lines if len(ln) > 2 and not ln.startswith("{") and not ln.startswith("[")
        ]
