import logging

from website_api_monitor.settings import (
    get_log_file,
    get_log_level,
    get_storage_file,
)


def test_default_log_level(monkeypatch):
    monkeypatch.delenv("MONITOR_LOG_LEVEL", raising=False)

    assert get_log_level() == logging.INFO


def test_custom_log_level(monkeypatch):
    monkeypatch.setenv("MONITOR_LOG_LEVEL", "DEBUG")

    assert get_log_level() == logging.DEBUG


def test_invalid_log_level_uses_info(monkeypatch):
    monkeypatch.setenv("MONITOR_LOG_LEVEL", "INVALID")

    assert get_log_level() == logging.INFO


def test_custom_log_file(monkeypatch):
    monkeypatch.setenv(
        "MONITOR_LOG_FILE",
        "custom/logs/application.log",
    )

    assert get_log_file().as_posix() == ("custom/logs/application.log")


def test_custom_storage_file(monkeypatch):
    monkeypatch.setenv(
        "MONITOR_STORAGE_FILE",
        "custom/data/history.json",
    )

    assert get_storage_file().as_posix() == ("custom/data/history.json")
