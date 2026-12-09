import time

import httpx

from website_api_monitor.models import EndpointConfig, MonitorResult


async def check_endpoint(
    endpoint: EndpointConfig,
    client: httpx.AsyncClient,
) -> MonitorResult:
    """
    Asynchronously check one website or API endpoint.

    Args:
        endpoint: Configuration for the endpoint.
        client: Shared asynchronous HTTP client.

    Returns:
        MonitorResult containing the health-check information.
    """

    start_time = time.perf_counter()

    try:
        response = await client.get(
            str(endpoint.url),
            timeout=endpoint.timeout,
        )

        response_time = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        return MonitorResult(
            endpoint_name=endpoint.name,
            url=str(endpoint.url),
            status_code=response.status_code,
            response_time_ms=response_time,
            is_available=response.is_success,
            error=None,
        )

    except httpx.TimeoutException:
        response_time = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        return MonitorResult(
            endpoint_name=endpoint.name,
            url=str(endpoint.url),
            response_time_ms=response_time,
            is_available=False,
            error="Request timed out",
        )

    except httpx.RequestError as error:
        response_time = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        return MonitorResult(
            endpoint_name=endpoint.name,
            url=str(endpoint.url),
            response_time_ms=response_time,
            is_available=False,
            error=str(error),
        )
