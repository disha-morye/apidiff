"""Reports — CLI table + JSON output."""
from __future__ import annotations

from typing import Any


def report(diff: dict[str, Any], classification: dict[str, Any]) -> dict[str, Any]:
    return {"breaking": classification.get("is_breaking"), "details": classification}
