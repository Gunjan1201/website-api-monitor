import httpx
import pytest

from website_api_monitor.client import check_endpoint
from website_api_monitor.models import EndpointConfig


def create_endpoint(
    name: str = "Test API",
    url: str = "https://example.com",
) -> EndpointConfig:
    return EndpointConfig(
        name=name,
        url=url,
        timeout=5.0,
        enabled=True,
    )


@pytest.mark.asyncio
async def test_successful_request():
    async def mock_handler(request):
        return httpx.Response(200)

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        result = await check_endpoint(create_endpoint(), client)

    assert result.status_code == 200
    assert result.is_available is True
    assert result.error is None
    assert result.response_time_ms >= 0


@pytest.mark.asyncio
async def test_server_error():
    async def mock_handler(request):
        return httpx.Response(503)

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        result = await check_endpoint(create_endpoint(), client)

    assert result.status_code == 503
    assert result.is_available is False
    assert result.error is None


@pytest.mark.asyncio
async def test_request_timeout():
    async def mock_handler(request):
        raise httpx.ReadTimeout(
            "Simulated timeout",
            request=request,
        )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        result = await check_endpoint(create_endpoint(), client)

    assert result.is_available is False
    assert result.error == "Request timed out"
    assert result.response_time_ms >= 0


@pytest.mark.asyncio
async def test_network_connection_error():
    async def mock_handler(request):
        raise httpx.ConnectError(
            "Simulated connection failure",
            request=request,
        )

    transport = httpx.MockTransport(mock_handler)

    async with httpx.AsyncClient(transport=transport) as client:
        result = await check_endpoint(create_endpoint(), client)

    assert result.is_available is False
    assert "Simulated connection failure" in result.error
