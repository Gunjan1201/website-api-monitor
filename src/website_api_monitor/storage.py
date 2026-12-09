import json
import logging
from pathlib import Path

from pydantic import ValidationError

from website_api_monitor.models import MonitorResult
from website_api_monitor.settings import get_storage_file

logger = logging.getLogger(__name__)


class StorageError(Exception):
    """Raised when monitoring results cannot be stored or loaded."""


def load_results(
    storage_path: Path | None = None,
) -> list[MonitorResult]:
    """
    Load previously saved monitoring results.

    Returns an empty list if the storage file does not exist
    or contains only whitespace.
    """

    if storage_path is None:
        storage_path = get_storage_file()

    if not storage_path.exists():
        logger.info(
            "No historical results file found at %s",
            storage_path,
        )
        return []

    try:
        content = storage_path.read_text(encoding="utf-8")

        if not content.strip():
            logger.warning(
                "Results file is empty: %s",
                storage_path,
            )
            return []

        data = json.loads(content)

        if not isinstance(data, list):
            raise StorageError("Monitoring results must be stored as a JSON list.")

        results = [MonitorResult.model_validate(item) for item in data]

        logger.info(
            "Loaded %d historical monitoring results",
            len(results),
        )

        return results

    except (OSError, json.JSONDecodeError, ValidationError) as error:
        logger.exception(
            "Unable to load monitoring results from %s",
            storage_path,
        )

        raise StorageError(f"Unable to load monitoring results: {error}") from error


def save_results(
    results: list[MonitorResult],
    storage_path: Path | None = None,
) -> int:
    """
    Append new monitoring results to existing history.

    Returns the total number of stored results.
    """

    if storage_path is None:
        storage_path = get_storage_file()

    try:
        existing_results = load_results(storage_path)

        all_results = existing_results + results

        storage_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        serialized_results = [result.model_dump(mode="json") for result in all_results]

        json_content = json.dumps(
            serialized_results,
            indent=4,
        )

        temporary_path = storage_path.with_suffix(".tmp")

        temporary_path.write_text(
            json_content,
            encoding="utf-8",
        )

        temporary_path.replace(storage_path)

        logger.info(
            "Saved %d new results. Total historical records: %d",
            len(results),
            len(all_results),
        )

        return len(all_results)

    except (OSError, StorageError) as error:
        logger.exception(
            "Unable to save monitoring results to %s",
            storage_path,
        )

        raise StorageError(f"Unable to save monitoring results: {error}") from error
