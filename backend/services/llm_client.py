"""Low-level LLM client — handles API calls, retries, and error handling."""

from __future__ import annotations

import time

from openai import OpenAI, APIStatusError, APITimeoutError, APIConnectionError

from backend.config import Settings
from backend.services.base_service import BaseService
from backend.utils import sanitize


class InsufficientBalanceError(Exception):
    """Gemini returned HTTP 402 — Insufficient Balance."""


class LLMClientError(Exception):
    """Generic LLM API failure."""


class LLMClient(BaseService):
    """OpenAI-compatible chat completion client with retry logic."""

    def __init__(self, settings: Settings | None = None) -> None:
        super().__init__(settings)

    def call(self, system_prompt: str, user_prompt: str, retries: int | None = None) -> str:
        """Send a chat completion request with retry and 402 handling."""
        client = self._build_client()
        max_retries = retries if retries is not None else self._settings.LLM_MAX_RETRIES

        for attempt in range(max_retries + 1):
            try:
                response = client.chat.completions.create(
                    model=self._settings.LLM_MODEL,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.3,
                    stream=False,
                )
                content = response.choices[0].message.content or ""
                return content.strip()

            except APIStatusError as exc:
                self._handle_status_error(exc, attempt, max_retries)
            except APITimeoutError:
                self._handle_timeout(attempt, max_retries)
            except APIConnectionError as exc:
                self._handle_connection_error(exc, attempt, max_retries)

        raise LLMClientError("LLM request failed after all retries.")

    # ── Private helpers ─────────────────────────────────────────

    def _build_client(self) -> OpenAI:
        return OpenAI(
            api_key=self._settings.GEMINI_API_KEY,
            base_url=self._settings.LLM_BASE_URL,
            timeout=self._settings.LLM_TIMEOUT,
        )

    def _handle_status_error(
        self, exc: APIStatusError, attempt: int, max_retries: int
    ) -> None:
        if exc.status_code == 402:
            self._log.error("Gemini 402 Insufficient Balance")
            raise InsufficientBalanceError(
                "LLM API balance insufficient. Please check your Gemini billing."
            ) from exc
        if exc.status_code == 429 and attempt < max_retries:
            wait = 2 ** (attempt + 1)
            self._log.warning("Gemini rate-limited, retrying in %ds…", wait)
            time.sleep(wait)
            return
        self._log.error("Gemini API error %d: %s", exc.status_code, sanitize(str(exc)))
        raise LLMClientError(f"LLM API error (HTTP {exc.status_code})") from exc

    def _handle_timeout(self, attempt: int, max_retries: int) -> None:
        if attempt < max_retries:
            self._log.warning("Gemini timeout, retry %d/%d", attempt + 1, max_retries)
            time.sleep(2)
            return
        raise LLMClientError("LLM service timed out after retries.")

    def _handle_connection_error(
        self, exc: APIConnectionError, attempt: int, max_retries: int
    ) -> None:
        if attempt < max_retries:
            self._log.warning("Gemini connection error, retry %d/%d", attempt + 1, max_retries)
            time.sleep(2)
            return
        raise LLMClientError("Cannot connect to LLM service.") from exc
