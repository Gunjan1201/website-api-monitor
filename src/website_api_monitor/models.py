from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class EndpointConfig(BaseModel):
    """Configuration for a website or API endpoint."""

    name: str = Field(min_length=2, max_length=50)

    url: HttpUrl

    timeout: float = Field(default=5.0, gt=0, le=60)

    enabled: bool = True


class MonitorResult(BaseModel):
    """Stores the result of an endpoint health check."""

    model_config = ConfigDict(validate_assignment=True)

    endpoint_name: str

    url: str

    status_code: int | None = None

    response_time_ms: float | None = None

    is_available: bool

    error: str | None = None

    checked_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
