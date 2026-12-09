from collections import defaultdict
from statistics import mean

from website_api_monitor.models import MonitorResult


def calculate_uptime(results: list[MonitorResult]) -> float:
    """
    Calculate the percentage of successful monitoring checks.
    """

    if not results:
        return 0.0

    successful_checks = sum(result.is_available for result in results)

    return round(
        (successful_checks / len(results)) * 100,
        2,
    )


def calculate_average_response_time(
    results: list[MonitorResult],
) -> float | None:
    """
    Calculate average response time, excluding missing measurements.
    """

    response_times = [
        result.response_time_ms
        for result in results
        if result.response_time_ms is not None
    ]

    if not response_times:
        return None

    return round(mean(response_times), 2)


def generate_report(
    results: list[MonitorResult],
) -> dict:
    """
    Generate overall and endpoint-specific monitoring statistics.
    """

    grouped_results = defaultdict(list)

    for result in results:
        grouped_results[result.endpoint_name].append(result)

    endpoint_reports = []

    for endpoint_name, endpoint_results in grouped_results.items():
        successful = sum(result.is_available for result in endpoint_results)

        failed = len(endpoint_results) - successful

        endpoint_reports.append(
            {
                "endpoint_name": endpoint_name,
                "total_checks": len(endpoint_results),
                "successful_checks": successful,
                "failed_checks": failed,
                "uptime_percentage": calculate_uptime(endpoint_results),
                "average_response_time_ms": (
                    calculate_average_response_time(endpoint_results)
                ),
            }
        )

    endpoint_reports.sort(key=lambda item: item["endpoint_name"].casefold())

    slowest_endpoint = max(
        endpoint_reports,
        key=lambda item: (
            item["average_response_time_ms"] is not None,
            item["average_response_time_ms"] or 0,
        ),
        default=None,
    )

    if (
        slowest_endpoint is not None
        and slowest_endpoint["average_response_time_ms"] is None
    ):
        slowest_endpoint = None

    successful_checks = sum(result.is_available for result in results)

    failed_checks = len(results) - successful_checks

    return {
        "total_checks": len(results),
        "successful_checks": successful_checks,
        "failed_checks": failed_checks,
        "uptime_percentage": calculate_uptime(results),
        "average_response_time_ms": (calculate_average_response_time(results)),
        "slowest_endpoint": slowest_endpoint,
        "endpoints": endpoint_reports,
    }


def print_report(report: dict) -> None:
    """
    Print the monitoring report in a readable terminal format.
    """

    print("\nHISTORICAL MONITORING REPORT")
    print("=" * 70)

    print(f"Total checks: {report['total_checks']}")
    print(f"Successful checks: {report['successful_checks']}")
    print(f"Failed checks: {report['failed_checks']}")
    print(f"Overall observed availability: {report['uptime_percentage']}%")

    average_time = report["average_response_time_ms"]

    if average_time is None:
        print("Average response time: N/A")
    else:
        print(f"Average response time: {average_time} ms")

    slowest = report["slowest_endpoint"]

    if slowest is None:
        print("Slowest endpoint: N/A")
    else:
        print(
            "Slowest endpoint: "
            f"{slowest['endpoint_name']} "
            f"({slowest['average_response_time_ms']} ms)"
        )

    print("\nENDPOINT BREAKDOWN")
    print("=" * 70)

    if not report["endpoints"]:
        print("No historical monitoring results available.")
        return

    for endpoint in report["endpoints"]:
        print(f"\nEndpoint: {endpoint['endpoint_name']}")
        print(f"Total checks: {endpoint['total_checks']}")
        print(f"Successful: {endpoint['successful_checks']}")
        print(f"Failed: {endpoint['failed_checks']}")
        print(f"Observed availability: {endpoint['uptime_percentage']}%")

        response_time = endpoint["average_response_time_ms"]

        if response_time is None:
            print("Average response time: N/A")
        else:
            print(f"Average response time: {response_time} ms")

        print("-" * 70)
