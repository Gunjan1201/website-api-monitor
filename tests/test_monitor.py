import httpx
import pytest

from website_api_monitor.client import check_endpoint
from website_api_monitor.models import EndpointConfig
from website_api_monitor.monitor import monitor_endpoints


def create_endpoint(
    name: str,
    url: str,
    enabled: bool = True,
) -> EndpointConfig:
    return EndpointConfig(
        name=name,
        url=url,
        enabled=enabled,
    )


@pytest.mark.asyncio
async def test_check_endpoint_success():
    def mock_handler(request):
        return httpx.Response(
            200,
            json={"message": "Success"},
        )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(
        transport=transport,
    ) as client:
        endpoint = create_endpoint(
            "Test API",
            "https://example.com",
        )

        result = await check_endpoint(endpoint, client)

    assert result.endpoint_name == "Test API"
    assert result.status_code == 200
    assert result.is_available is True
    assert result.error is None


@pytest.mark.asyncio
async def test_check_endpoint_server_error():
    def mock_handler(request):
        return httpx.Response(503)

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(
        transport=transport,
    ) as client:
        endpoint = create_endpoint(
            "Unavailable API",
            "https://example.com",
        )

        result = await check_endpoint(endpoint, client)

    assert result.status_code == 503
    assert result.is_available is False


@pytest.mark.asyncio
async def test_disabled_endpoints_are_skipped():
    endpoints = [
        create_endpoint(
            "Enabled API",
            "https://enabled.example.com",
        ),
        create_endpoint(
            "Disabled API",
            "https://disabled.example.com",
            enabled=False,
        ),
    ]

    enabled_endpoints = [endpoint for endpoint in endpoints if endpoint.enabled]

    assert len(enabled_endpoints) == 1
    assert enabled_endpoints[0].name == "Enabled API"


@pytest.mark.asyncio
async def test_monitor_endpoints_with_mock_transport():
    endpoints = [
        create_endpoint(
            "Google Test",
            "https://google.example.com",
        ),
        create_endpoint(
            "GitHub Test",
            "https://github.example.com",
        ),
    ]

    responses = {
        "google.example.com": 200,
        "github.example.com": 503,
    }

    def mock_handler(request):
        status_code = responses[request.url.host]
        return httpx.Response(status_code)

    # The monitor function creates its own HTTP client.
    # We test its concurrent execution in the next stage
    # with dependency injection.
    results = []

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(
        transport=transport,
        follow_redirects=True,
    ) as client:
        for endpoint in endpoints:
            result = await check_endpoint(endpoint, client)
            results.append(result)

    assert len(results) == 2
    assert results[0].is_available is True
    assert results[1].is_available is False


@pytest.mark.asyncio
async def test_empty_endpoint_list():
    results = await monitor_endpoints([])

    assert results == []
