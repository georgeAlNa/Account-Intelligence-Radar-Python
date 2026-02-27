"""Abstract base for all services — provides logging and settings."""

from __future__ import annotations

from abc import ABC

from backend.config import Settings, settings as _default_settings
from backend.utils import get_logger


class BaseService(ABC):
    """Common base that injects a logger and application settings."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or _default_settings
        self._log = get_logger(self.__class__.__qualname__)
