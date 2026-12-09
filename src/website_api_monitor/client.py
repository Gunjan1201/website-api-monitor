import logging
import time

import httpx

from website_api_monitor.models import EndpointConfig, MonitorResult

logger = logging.getLogger(__name__)


async def check_endpoint(
    endpoint: EndpointConfig,
    client: httpx.AsyncClient,
) -> MonitorResult:
    """
    Asynchronously check one website or API endpoint.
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

        is_available = response.is_success

        if is_available:
            logger.info(
                "Endpoint %s returned HTTP %s in %.2f ms",
                endpoint.name,
                response.status_code,
                response_time,
            )
        else:
            logger.warning(
                "Endpoint %s returned HTTP %s",
                endpoint.name,
                response.status_code,
            )

        return MonitorResult(
            endpoint_name=endpoint.name,
            url=str(endpoint.url),
            status_code=response.status_code,
            response_time_ms=response_time,
            is_available=is_available,
            error=None,
        )

    except httpx.TimeoutException:
        response_time = round(
            (time.perf_counter() - start_time) * 1000,
            2,
        )

        logger.warning(
            "Endpoint %s timed out after %.2f ms",
            endpoint.name,
            response_time,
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

        logger.error(
            "Request failed for endpoint %s: %s",
            endpoint.name,
            error,
        )

        return MonitorResult(
            endpoint_name=endpoint.name,
            url=str(endpoint.url),
            response_time_ms=response_time,
            is_available=False,
            error=str(error),
        )
