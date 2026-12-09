import asyncio

import httpx
import pytest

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
        timeout=5.0,
        enabled=enabled,
    )


@pytest.mark.asyncio
async def test_monitor_multiple_endpoints():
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

    async def mock_handler(request):
        status_code = responses[request.url.host]
        return httpx.Response(status_code)

    transport = httpx.MockTransport(mock_handler)

    results = await monitor_endpoints(
        endpoints,
        transport=transport,
    )

    assert len(results) == 2
    assert results[0].is_available is True
    assert results[1].is_available is False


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

    requested_hosts = []

    async def mock_handler(request):
        requested_hosts.append(request.url.host)
        return httpx.Response(200)

    transport = httpx.MockTransport(mock_handler)

    results = await monitor_endpoints(
        endpoints,
        transport=transport,
    )

    assert len(results) == 1
    assert results[0].endpoint_name == "Enabled API"
    assert requested_hosts == ["enabled.example.com"]


@pytest.mark.asyncio
async def test_empty_endpoint_list():
    results = await monitor_endpoints([])

    assert results == []


@pytest.mark.asyncio
async def test_endpoints_are_checked_concurrently():
    endpoints = [
        create_endpoint(
            f"API {number}",
            f"https://api{number}.example.com",
        )
        for number in range(3)
    ]

    active_requests = 0
    max_active_requests = 0

    async def mock_handler(request):
        nonlocal active_requests, max_active_requests

        active_requests += 1
        max_active_requests = max(
            max_active_requests,
            active_requests,
        )

        await asyncio.sleep(0.1)

        active_requests -= 1

        return httpx.Response(200)

    transport = httpx.MockTransport(mock_handler)

    results = await monitor_endpoints(
        endpoints,
        transport=transport,
    )

    assert len(results) == 3
    assert all(result.is_available for result in results)
    assert max_active_requests > 1


@pytest.mark.asyncio
async def test_one_failed_endpoint_does_not_stop_others():
    endpoints = [
        create_endpoint(
            "Working API",
            "https://working.example.com",
        ),
        create_endpoint(
            "Failing API",
            "https://failing.example.com",
        ),
    ]

    async def mock_handler(request):
        if request.url.host == "failing.example.com":
            raise httpx.ConnectError(
                "Connection failed",
                request=request,
            )

        return httpx.Response(200)

    transport = httpx.MockTransport(mock_handler)

    results = await monitor_endpoints(
        endpoints,
        transport=transport,
    )

    assert len(results) == 2
    assert results[0].is_available is True
    assert results[1].is_available is False
