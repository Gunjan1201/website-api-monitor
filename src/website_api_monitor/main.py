import asyncio
import logging

from website_api_monitor.config import load_endpoints
from website_api_monitor.exceptions import ConfigurationError
from website_api_monitor.logging_config import setup_logging
from website_api_monitor.monitor import monitor_endpoints
from website_api_monitor.reports import generate_report, print_report
from website_api_monitor.storage import (
    StorageError,
    load_results,
    save_results,
)

logger = logging.getLogger(__name__)


async def run_monitoring() -> None:
    """Run the complete monitoring workflow."""

    logger.info("Website and API Health Monitor started")

    endpoints = load_endpoints()

    results = await monitor_endpoints(endpoints)

    save_results(results)

    historical_results = load_results()

    report = generate_report(historical_results)

    print_report(report)

    logger.info("Website and API Health Monitor completed")


def main() -> None:
    """Application entry point."""

    setup_logging()

    try:
        asyncio.run(run_monitoring())

    except (ConfigurationError, StorageError) as error:
        logger.error("Application could not continue: %s", error)
        raise SystemExit(1) from error

    except KeyboardInterrupt:
        logger.warning("Monitoring interrupted by user")
        raise SystemExit(130) from None

    except Exception:
        logger.exception("Unexpected application failure")
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
