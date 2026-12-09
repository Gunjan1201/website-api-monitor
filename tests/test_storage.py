import json

import pytest

from website_api_monitor.models import MonitorResult
from website_api_monitor.storage import (
    StorageError,
    load_results,
    save_results,
)


def create_result(
    name: str = "Google",
    status_code: int = 200,
    is_available: bool = True,
) -> MonitorResult:
    return MonitorResult(
        endpoint_name=name,
        url="https://www.google.com",
        status_code=status_code,
        response_time_ms=250.5,
        is_available=is_available,
    )


def test_load_results_when_file_does_not_exist(tmp_path):
    storage_file = tmp_path / "results.json"

    results = load_results(storage_file)

    assert results == []


def test_save_results_creates_json_file(tmp_path):
    storage_file = tmp_path / "results.json"

    results = [create_result()]

    total = save_results(results, storage_file)

    assert total == 1
    assert storage_file.exists()


def test_load_results_when_file_is_empty(tmp_path):
    storage_file = tmp_path / "results.json"
    storage_file.write_text("", encoding="utf-8")

    results = load_results(storage_file)

    assert results == []


def test_load_saved_results(tmp_path):
    storage_file = tmp_path / "results.json"

    original_results = [create_result()]

    save_results(original_results, storage_file)

    loaded_results = load_results(storage_file)

    assert len(loaded_results) == 1
    assert loaded_results[0].endpoint_name == "Google"
    assert loaded_results[0].status_code == 200
    assert loaded_results[0].is_available is True


def test_save_results_appends_to_existing_history(tmp_path):
    storage_file = tmp_path / "results.json"

    first_run = [
        create_result("Google"),
    ]

    second_run = [
        create_result("GitHub", 503, False),
    ]

    save_results(first_run, storage_file)
    total = save_results(second_run, storage_file)

    loaded_results = load_results(storage_file)

    assert total == 2
    assert len(loaded_results) == 2
    assert loaded_results[0].endpoint_name == "Google"
    assert loaded_results[1].endpoint_name == "GitHub"


def test_saved_datetime_is_restored(tmp_path):
    storage_file = tmp_path / "results.json"

    original_result = create_result()

    save_results([original_result], storage_file)

    loaded_results = load_results(storage_file)

    assert loaded_results[0].checked_at == original_result.checked_at


def test_load_invalid_json(tmp_path):
    storage_file = tmp_path / "results.json"

    storage_file.write_text(
        "{invalid json",
        encoding="utf-8",
    )

    with pytest.raises(StorageError):
        load_results(storage_file)


def test_load_invalid_result_structure(tmp_path):
    storage_file = tmp_path / "results.json"

    invalid_data = [
        {
            "endpoint_name": "Google",
            "url": "https://www.google.com",
        }
    ]

    storage_file.write_text(
        json.dumps(invalid_data),
        encoding="utf-8",
    )

    with pytest.raises(StorageError):
        load_results(storage_file)


def test_load_results_requires_json_list(tmp_path):
    storage_file = tmp_path / "results.json"

    storage_file.write_text(
        json.dumps({"endpoint_name": "Google"}),
        encoding="utf-8",
    )

    with pytest.raises(StorageError):
        load_results(storage_file)
