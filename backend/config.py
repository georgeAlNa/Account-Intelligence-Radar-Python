"""
Application configuration loaded from environment variables.
Uses pydantic-settings for validation and .env file support.
"""

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Central configuration – all secrets come from .env, never hardcoded."""

    # --- API Keys ---
    GEMINI_API_KEY: str = Field(default="", description="Gemini API key")
    FIRECRAWL_API_KEY: str = Field(default="", description="Firecrawl extraction API key")

    # --- LLM settings ---
    LLM_BASE_URL: str = Field(default="https://generativelanguage.googleapis.com/v1beta/openai/", description="OpenAI-compatible base URL")
    LLM_MODEL: str = Field(default="gemini-2.5-flash", description="Model identifier")
    LLM_TIMEOUT: int = Field(default=60, description="LLM request timeout in seconds")
    LLM_MAX_RETRIES: int = Field(default=2, description="Max retries on transient errors")

    # --- Search settings ---
    SERP_MAX_RESULTS: int = Field(default=10, description="Max search results to fetch")

    # --- Firecrawl settings ---
    FIRECRAWL_TIMEOUT: int = Field(default=120, description="Firecrawl extraction timeout")

    # --- Pipeline ---
    MAX_URLS_TO_EXTRACT: int = Field(default=5, description="Max URLs passed to Firecrawl")
    GEO_TOP_N: int = Field(default=5, description="Default top-N companies in geography mode")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


# Singleton instance
settings = Settings()
