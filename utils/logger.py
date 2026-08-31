"""
Centralized logging configuration for Mythic Gesture Engine.
Each module should call get_logger(__name__) to obtain a named logger.
"""

import logging
import os
from pathlib import Path


_LOG_DIR = Path(__file__).parent.parent / "logs"
_LOG_FILE = _LOG_DIR / "mge.log"
_initialized = False


def setup_logging(level: str = "INFO") -> None:
    """Initialize logging system. Call once at app startup."""
    global _initialized
    if _initialized:
        return

    _LOG_DIR.mkdir(exist_ok=True)

    numeric_level = getattr(logging, level.upper(), logging.INFO)

    formatter = logging.Formatter(
        fmt="%(asctime)s [%(name)-20s] %(levelname)-8s %(message)s",
        datefmt="%H:%M:%S"
    )

    # File handler — full debug log
    file_handler = logging.FileHandler(_LOG_FILE, mode="w", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console handler — respects configured level
    console_handler = logging.StreamHandler()
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)

    root = logging.getLogger("mge")
    root.setLevel(logging.DEBUG)
    root.addHandler(file_handler)
    root.addHandler(console_handler)
    root.propagate = False

    _initialized = True
    root.info("MGE logging initialized. Log file: %s", _LOG_FILE)


def get_logger(name: str) -> logging.Logger:
    """
    Return a named child logger under the 'mge' root.
    Usage: logger = get_logger(__name__)
    """
    if not _initialized:
        setup_logging()
    # Strip leading 'mge.' if it already exists
    clean = name.replace("mge.", "").replace("MGE.", "")
    return logging.getLogger(f"mge.{clean}")
