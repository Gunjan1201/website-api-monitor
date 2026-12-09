from website_api_monitor.config import load_endpoints


def main():
    endpoints = load_endpoints()

    print("\nCONFIGURED MONITORING ENDPOINTS")
    print("=" * 55)

    for endpoint in endpoints:
        print(f"Name: {endpoint.name}")
        print(f"URL: {endpoint.url}")
        print(f"Timeout: {endpoint.timeout} seconds")
        print(f"Enabled: {endpoint.enabled}")
        print("-" * 55)

    enabled_endpoints = [endpoint for endpoint in endpoints if endpoint.enabled]

    print(f"\nTotal endpoints: {len(endpoints)}")
    print(f"Enabled endpoints: {len(enabled_endpoints)}")
    print(f"Disabled endpoints: {len(endpoints) - len(enabled_endpoints)}")


if __name__ == "__main__":
    main()
