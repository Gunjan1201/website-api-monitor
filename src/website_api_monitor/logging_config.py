import logging

from website_api_monitor.settings import (
    get_log_file,
    get_log_level,
)


def setup_logging() -> None:
    """Configure console and file logging."""

    log_file = get_log_file()

    log_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    logging.basicConfig(
        level=get_log_level(),
        format=("%(asctime)s | %(levelname)s | %(name)s | %(message)s"),
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                log_file,
                encoding="utf-8",
            ),
        ],
        force=True,
    )
