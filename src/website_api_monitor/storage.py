import json
from pathlib import Path

from pydantic import ValidationError

from website_api_monitor.models import MonitorResult

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STORAGE_FILE = PROJECT_ROOT / "data" / "results.json"


class StorageError(Exception):
    """Raised when monitoring results cannot be stored or loaded."""


def load_results(
    storage_path: Path = DEFAULT_STORAGE_FILE,
) -> list[MonitorResult]:
    """
    Load previously saved monitoring results.

    Returns an empty list if the storage file does not exist.
    """

    if not storage_path.exists():
        return []

    try:
        content = storage_path.read_text(encoding="utf-8")
        if not content.strip():
            return []

        data = json.loads(content)

        if not isinstance(data, list):
            raise StorageError("Monitoring results must be stored as a JSON list.")

        return [MonitorResult.model_validate(item) for item in data]

    except (OSError, json.JSONDecodeError, ValidationError) as error:
        raise StorageError(f"Unable to load monitoring results: {error}") from error


def save_results(
    results: list[MonitorResult],
    storage_path: Path = DEFAULT_STORAGE_FILE,
) -> int:
    """
    Append new monitoring results to the existing JSON history.

    Returns the total number of stored results.
    """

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

        return len(all_results)

    except (OSError, StorageError) as error:
        raise StorageError(f"Unable to save monitoring results: {error}") from error
