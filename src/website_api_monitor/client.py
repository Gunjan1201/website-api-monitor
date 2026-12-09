import time

import httpx

from website_api_monitor.models import EndpointConfig, MonitorResult


def check_endpoint(endpoint: EndpointConfig) -> MonitorResult:
    """
    Send an HTTP GET request and return structured
    endpoint health information.
    """

    start_time = time.perf_counter()

    try:
        response = httpx.get(
            str(endpoint.url),
            timeout=endpoint.timeout,
            follow_redirects=True,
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
        return MonitorResult(
            endpoint_name=endpoint.name,
            url=str(endpoint.url),
            response_time_ms=round(
                (time.perf_counter() - start_time) * 1000,
                2,
            ),
            is_available=False,
            error="Request timed out",
        )

    except httpx.RequestError as error:
        return MonitorResult(
            endpoint_name=endpoint.name,
            url=str(endpoint.url),
            response_time_ms=round(
                (time.perf_counter() - start_time) * 1000,
                2,
            ),
            is_available=False,
            error=str(error),
        )
