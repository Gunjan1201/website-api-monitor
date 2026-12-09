import json
from pathlib import Path

from pydantic import ValidationError

from website_api_monitor.exceptions import ConfigurationError
from website_api_monitor.models import EndpointConfig

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_CONFIG_FILE = PROJECT_ROOT / "config" / "endpoints.json"


def load_endpoints(
    config_path: Path = DEFAULT_CONFIG_FILE,
) -> list[EndpointConfig]:
    """
    Load endpoint configurations from a JSON file
    and validate them using Pydantic.
    """

    try:
        content = config_path.read_text(encoding="utf-8")

        data = json.loads(content)

        if not isinstance(data, list):
            raise ConfigurationError("Endpoint configuration must contain a JSON list.")

        endpoints = [EndpointConfig.model_validate(item) for item in data]

        names = [endpoint.name.casefold() for endpoint in endpoints]

        if len(names) != len(set(names)):
            raise ConfigurationError("Endpoint names must be unique.")

        return endpoints

    except (OSError, json.JSONDecodeError, ValidationError) as error:
        raise ConfigurationError(
            f"Unable to load endpoint configuration: {error}"
        ) from error
