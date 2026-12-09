import asyncio

from website_api_monitor.config import load_endpoints
from website_api_monitor.monitor import monitor_endpoints
from website_api_monitor.reports import generate_report, print_report
from website_api_monitor.storage import load_results, save_results


async def main():
    endpoints = load_endpoints()

    print("\nWEBSITE & API HEALTH MONITOR")
    print("=" * 70)

    results = await monitor_endpoints(endpoints)

    for result in results:
        print(f"\nEndpoint: {result.endpoint_name}")
        print(f"URL: {result.url}")
        print(f"HTTP Status: {result.status_code}")
        print(f"Response Time: {result.response_time_ms} ms")
        print(f"Available: {result.is_available}")
        print(f"Error: {result.error}")
        print("-" * 70)

    total_stored = save_results(results)

    print("\nSTORAGE SUMMARY")
    print("=" * 70)
    print(f"New results saved: {len(results)}")
    print(f"Total historical records: {total_stored}")

    historical_results = load_results()

    report = generate_report(historical_results)

    print_report(report)


if __name__ == "__main__":
    asyncio.run(main())
