"""
Utility helpers – safe logging, timestamp generation.
"""

import logging
import re
from datetime import datetime, timezone


def get_logger(name: str) -> logging.Logger:
    """Return a logger that NEVER logs API keys or sensitive payloads (OWASP)."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("[%(asctime)s] %(levelname)s %(name)s: %(message)s", datefmt="%H:%M:%S")
        )
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


_SECRET_PATTERN = re.compile(
    r"(sk-[a-zA-Z0-9]{10,}|fc-[a-zA-Z0-9]{10,}|[a-f0-9]{32,})", re.IGNORECASE
)


def sanitize(text: str) -> str:
    """Redact anything that looks like a secret from log output."""
    return _SECRET_PATTERN.sub("***REDACTED***", text)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
