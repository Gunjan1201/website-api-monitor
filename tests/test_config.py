import json

import pytest

from website_api_monitor.config import load_endpoints
from website_api_monitor.exceptions import ConfigurationError


def test_load_valid_configuration(tmp_path):
    config_file = tmp_path / "endpoints.json"

    configuration = [
        {
            "name": "Google",
            "url": "https://www.google.com",
            "timeout": 5.0,
            "enabled": True,
        }
    ]

    config_file.write_text(
        json.dumps(configuration),
        encoding="utf-8",
    )

    endpoints = load_endpoints(config_file)

    assert len(endpoints) == 1
    assert endpoints[0].name == "Google"


def test_load_missing_configuration(tmp_path):
    config_file = tmp_path / "missing.json"

    with pytest.raises(ConfigurationError):
        load_endpoints(config_file)


def test_load_invalid_json(tmp_path):
    config_file = tmp_path / "endpoints.json"

    config_file.write_text(
        "{invalid json",
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError):
        load_endpoints(config_file)


def test_load_invalid_endpoint(tmp_path):
    config_file = tmp_path / "endpoints.json"

    configuration = [
        {
            "name": "Google",
            "url": "invalid-url",
            "timeout": 5.0,
            "enabled": True,
        }
    ]

    config_file.write_text(
        json.dumps(configuration),
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError):
        load_endpoints(config_file)


def test_configuration_must_be_a_list(tmp_path):
    config_file = tmp_path / "endpoints.json"

    config_file.write_text(
        json.dumps({"name": "Google"}),
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError):
        load_endpoints(config_file)


def test_duplicate_endpoint_names_are_rejected(tmp_path):
    config_file = tmp_path / "endpoints.json"

    configuration = [
        {
            "name": "Google",
            "url": "https://www.google.com",
        },
        {
            "name": "google",
            "url": "https://www.google.co.uk",
        },
    ]

    config_file.write_text(
        json.dumps(configuration),
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError):
        load_endpoints(config_file)
