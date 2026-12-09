import pytest
from pydantic import ValidationError

from website_api_monitor.models import EndpointConfig, MonitorResult


def test_valid_endpoint_configuration():
    endpoint = EndpointConfig(
        name="Google",
        url="https://www.google.com",
        timeout=5.0,
        enabled=True,
    )

    assert endpoint.name == "Google"
    assert endpoint.timeout == 5.0
    assert endpoint.enabled is True


def test_invalid_endpoint_url():
    with pytest.raises(ValidationError):
        EndpointConfig(
            name="Google",
            url="not-a-valid-url",
        )


def test_invalid_timeout():
    with pytest.raises(ValidationError):
        EndpointConfig(
            name="Google",
            url="https://www.google.com",
            timeout=0,
        )


def test_default_endpoint_values():
    endpoint = EndpointConfig(
        name="Google",
        url="https://www.google.com",
    )

    assert endpoint.timeout == 5.0
    assert endpoint.enabled is True


def test_monitor_result_creation():
    result = MonitorResult(
        endpoint_name="Google",
        url="https://www.google.com",
        status_code=200,
        response_time_ms=250.0,
        is_available=True,
    )

    assert result.status_code == 200
    assert result.is_available is True
    assert result.error is None
    assert result.checked_at is not None
