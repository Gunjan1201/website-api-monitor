from website_api_monitor.client import check_endpoint
from website_api_monitor.config import load_endpoints


def main():
    endpoints = load_endpoints()

    print("\nWEBSITE & API HEALTH CHECK")
    print("=" * 60)

    for endpoint in endpoints:
        if not endpoint.enabled:
            continue

        result = check_endpoint(endpoint)

        print(f"\nEndpoint: {result.endpoint_name}")
        print(f"URL: {result.url}")
        print(f"HTTP Status: {result.status_code}")
        print(f"Response Time: {result.response_time_ms} ms")
        print(f"Available: {result.is_available}")
        print(f"Error: {result.error}")

        print("-" * 60)


if __name__ == "__main__":
    main()
