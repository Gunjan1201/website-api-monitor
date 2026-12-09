from website_api_monitor.models import MonitorResult
from website_api_monitor.reports import (
    calculate_average_response_time,
    calculate_uptime,
    generate_report,
)


def create_result(
    name: str,
    status_code: int | None,
    response_time: float | None,
    available: bool,
) -> MonitorResult:
    return MonitorResult(
        endpoint_name=name,
        url=f"https://{name.lower().replace(' ', '')}.example.com",
        status_code=status_code,
        response_time_ms=response_time,
        is_available=available,
    )


def test_calculate_uptime():
    results = [
        create_result("Google", 200, 100.0, True),
        create_result("Google", 200, 200.0, True),
        create_result("Google", 503, 150.0, False),
        create_result("Google", 200, 120.0, True),
    ]

    uptime = calculate_uptime(results)

    assert uptime == 75.0


def test_calculate_uptime_with_empty_results():
    assert calculate_uptime([]) == 0.0


def test_calculate_average_response_time():
    results = [
        create_result("Google", 200, 100.0, True),
        create_result("Google", 200, 200.0, True),
        create_result("Google", 503, 300.0, False),
    ]

    average = calculate_average_response_time(results)

    assert average == 200.0


def test_average_response_time_ignores_missing_values():
    results = [
        create_result("Google", 200, 100.0, True),
        create_result("Google", None, None, False),
        create_result("Google", 200, 300.0, True),
    ]

    average = calculate_average_response_time(results)

    assert average == 200.0


def test_average_response_time_with_no_measurements():
    results = [
        create_result("Google", None, None, False),
    ]

    assert calculate_average_response_time(results) is None


def test_generate_report():
    results = [
        create_result("Google", 200, 100.0, True),
        create_result("Google", 503, 200.0, False),
        create_result("GitHub", 200, 300.0, True),
    ]

    report = generate_report(results)

    assert report["total_checks"] == 3
    assert report["successful_checks"] == 2
    assert report["failed_checks"] == 1
    assert report["uptime_percentage"] == 66.67
    assert report["average_response_time_ms"] == 200.0
    assert report["slowest_endpoint"]["endpoint_name"] == "GitHub"
    assert len(report["endpoints"]) == 2


def test_generate_report_with_empty_history():
    report = generate_report([])

    assert report["total_checks"] == 0
    assert report["successful_checks"] == 0
    assert report["failed_checks"] == 0
    assert report["uptime_percentage"] == 0.0
    assert report["average_response_time_ms"] is None
    assert report["slowest_endpoint"] is None
    assert report["endpoints"] == []


def test_endpoint_reports_have_independent_metrics():
    results = [
        create_result("Google", 200, 100.0, True),
        create_result("Google", 503, 200.0, False),
        create_result("GitHub", 200, 300.0, True),
        create_result("GitHub", 200, 500.0, True),
    ]

    report = generate_report(results)

    endpoints = {
        endpoint["endpoint_name"]: endpoint for endpoint in report["endpoints"]
    }

    assert endpoints["Google"]["uptime_percentage"] == 50.0
    assert endpoints["GitHub"]["uptime_percentage"] == 100.0

    assert endpoints["Google"]["average_response_time_ms"] == 150.0
    assert endpoints["GitHub"]["average_response_time_ms"] == 400.0


def test_generate_report_when_response_times_are_missing():
    results = [
        create_result("Google", None, None, False),
        create_result("GitHub", 200, 100.0, True),
    ]

    report = generate_report(results)

    assert report["average_response_time_ms"] == 100.0
    assert report["slowest_endpoint"]["endpoint_name"] == "GitHub"
