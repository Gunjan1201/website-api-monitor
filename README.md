
# Website & API Health Monitor

A Python-based asynchronous monitoring application that checks the availability and response time of websites and REST API endpoints.

The application uses HTTPX and asyncio to monitor multiple endpoints concurrently, handles HTTP and network errors, stores historical monitoring results in JSON, and generates uptime and response-time reports.

## Features

- Monitor multiple websites and REST API endpoints.
- Perform asynchronous HTTP requests using asyncio and HTTPX.
- Measure endpoint response times in milliseconds.
- Identify successful responses and HTTP errors.
- Handle request timeouts and network failures.
- Enable or disable endpoints through JSON configuration.
- Store historical monitoring results in JSON.
- Calculate endpoint uptime percentages.
- Calculate average response times.
- Identify the slowest monitored endpoint.
- Generate application logs.
- Configure logging and storage paths through environment variables.
- Automated testing with pytest and HTTPX MockTransport.

## Technology Stack

- Python
- HTTPX
- asyncio
- Pydantic
- JSON
- pytest
- pytest-asyncio
- pytest-cov
- Ruff
- uv

## Project Structure

```text
website-api-monitor/
├── config/
│   └── endpoints.json
├── data/
├── logs/
├── src/
│   └── website_api_monitor/
│       ├── main.py
│       ├── models.py
│       ├── config.py
│       ├── settings.py
│       ├── logging_config.py
│       ├── client.py
│       ├── monitor.py
│       ├── storage.py
│       ├── reports.py
│       └── exceptions.py
├── tests/
├── pyproject.toml
├── uv.lock
├── README.md
└── .gitignore
```

## Requirements

- Python 3.12 or newer
- uv

## Installation

Clone the repository:

```bash
git clone https://github.com/Gunjan1201/website-api-monitor.git
cd website-api-monitor
```

Install project dependencies:

```bash
uv sync
```

## Configuration

Edit `config/endpoints.json` to add or modify monitored endpoints.

Example:

```json
[
    {
        "name": "Google",
        "url": "https://www.google.com",
        "timeout": 5.0,
        "enabled": true
    },
    {
        "name": "GitHub API",
        "url": "https://api.github.com",
        "timeout": 5.0,
        "enabled": true
    }
]
```

Configuration fields:

| Field | Description |
|---|---|
| name | Endpoint display name |
| url | Website or API URL |
| timeout | Request timeout in seconds |
| enabled | Whether the endpoint should be monitored |

## Running the Application

Run the monitor:

```bash
uv run website-api-monitor
```

The application checks enabled endpoints, saves results, and generates a historical report.

## Environment Variables

The application supports optional environment variables:

| Variable | Purpose | Default |
|---|---|---|
| MONITOR_LOG_LEVEL | Logging level | INFO |
| MONITOR_LOG_FILE | Log file path | logs/monitor.log |
| MONITOR_STORAGE_FILE | Results storage path | data/results.json |

Example in PowerShell:

```powershell
$env:MONITOR_LOG_LEVEL = "DEBUG"
uv run website-api-monitor
```

## Running Tests

Run all tests:

```bash
uv run pytest -v
```

Run tests with coverage:

```bash
uv run pytest --cov=website_api_monitor --cov-report=term-missing
```

Run Ruff:

```bash
uv run ruff check .
uv run ruff format --check .
```

## Learning Outcomes

This project demonstrates practical experience with:

- Python application development
- Asynchronous programming
- REST API communication
- HTTP status codes and exception handling
- Pydantic data validation
- JSON persistence
- Logging and environment configuration
- Automated testing and mocking
- Code quality and formatting

## Future Improvements

- Add scheduled monitoring at configurable intervals.
- Add email or notification alerts when endpoints fail.
- Add a web dashboard for monitoring history.
- Add SQLite or PostgreSQL persistence.
- Expose monitoring results through a REST API.
- Add historical uptime charts.


