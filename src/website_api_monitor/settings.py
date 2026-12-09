import logging
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def get_log_level() -> int:
    """Return the configured logging level."""

    level_name = (
        os.getenv(
            "MONITOR_LOG_LEVEL",
            "INFO",
        )
        .strip()
        .upper()
    )

    level = getattr(logging, level_name, None)

    if not isinstance(level, int):
        return logging.INFO

    return level


def get_log_file() -> Path:
    """Return the configured application log file."""

    configured_path = os.getenv("MONITOR_LOG_FILE")

    if configured_path:
        return Path(configured_path).expanduser()

    return PROJECT_ROOT / "logs" / "monitor.log"


def get_storage_file() -> Path:
    """Return the configured monitoring results file."""

    configured_path = os.getenv("MONITOR_STORAGE_FILE")

    if configured_path:
        return Path(configured_path).expanduser()

    return PROJECT_ROOT / "data" / "results.json"
