"""Request specification schema and validation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class AuthHeader(BaseModel):
    """Authorization header configuration."""

    name: str = Field(default="Authorization", description="Header name")
    value: str = Field(description="Header value (can use token: env var)")


class RequestSpec(BaseModel):
    """Single HTTP request specification."""

    id: str = Field(..., description="Unique request identifier")
    method: str = Field(default="GET", description="HTTP method")
    path: str = Field(..., description="Request path (e.g., /users/{id})")
    query: dict[str, Any] | None = Field(default=None, description="Query params")
    headers: dict[str, str] | None = Field(default=None, description="Request headers")
    auth: AuthHeader | None = Field(default=None, description="Auth config")
    timeout: float = Field(default=30.0, description="Request timeout in seconds")
    retries: int = Field(default=2, description="Number of retries")
    describe: str | None = Field(default=None, description="Human-readable description")


class ApiSet(BaseModel):
    """Collection of requests for comparing two API versions."""

    name: str = Field(..., description="API set name")
    version_a: str = Field(..., description="Base URL for version A")
    version_b: str = Field(..., description="Base URL for version B")
    requests: list[RequestSpec] = Field(default_factory=list, description="Requests to replay")


def load_request_spec(path: str | Path) -> ApiSet:
    """Load and validate a request specification from YAML file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Request spec not found: {path}")

    with open(path, "r") as f:
        data = yaml.safe_load(f)

    return ApiSet(**data)


def validate_request_spec(path: str | Path) -> tuple[bool, list[str]]:
    """Validate a request spec file, returning (is_valid, errors)."""
    errors: list[str] = []
    try:
        spec = load_request_spec(path)
        if not spec.requests:
            errors.append(f"'requests' list is empty in {path}")
    except yaml.YAMLError as e:
        errors.append(f"YAML parse error: {e}")
    except Exception as e:
        errors.append(f"Validation error: {e}")

    return len(errors) == 0, errors