import asyncio
import logging

import httpx

from website_api_monitor.client import check_endpoint
from website_api_monitor.models import EndpointConfig, MonitorResult

logger = logging.getLogger(__name__)


async def monitor_endpoints(
    endpoints: list[EndpointConfig],
    transport: httpx.AsyncBaseTransport | None = None,
) -> list[MonitorResult]:
    enabled_endpoints = [endpoint for endpoint in endpoints if endpoint.enabled]

    if not enabled_endpoints:
        logger.warning("No enabled endpoints found.")
        return []

    logger.info(
        "Starting monitoring for %d endpoints",
        len(enabled_endpoints),
    )

    async with httpx.AsyncClient(
        follow_redirects=True,
        transport=transport,
    ) as client:
        tasks = [check_endpoint(endpoint, client) for endpoint in enabled_endpoints]

        results = await asyncio.gather(*tasks)

    successful = sum(result.is_available for result in results)
    failed = len(results) - successful

    logger.info(
        "Monitoring completed. Successful: %d, Failed: %d",
        successful,
        failed,
    )

    return results
