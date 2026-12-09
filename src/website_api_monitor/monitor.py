import asyncio

import httpx

from website_api_monitor.client import check_endpoint
from website_api_monitor.models import EndpointConfig, MonitorResult


async def monitor_endpoints(
    endpoints: list[EndpointConfig],
) -> list[MonitorResult]:
    """
    Check all enabled endpoints concurrently.

    Args:
        endpoints: List of configured endpoints.

    Returns:
        List of health-check results.
    """

    enabled_endpoints = [endpoint for endpoint in endpoints if endpoint.enabled]

    if not enabled_endpoints:
        return []

    async with httpx.AsyncClient(
        follow_redirects=True,
    ) as client:
        tasks = [check_endpoint(endpoint, client) for endpoint in enabled_endpoints]

        results = await asyncio.gather(*tasks)

    return results
