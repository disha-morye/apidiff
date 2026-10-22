"""Response diffing — status codes, JSON schema drift, value changes, headers."""

from __future__ import annotations

from typing import Any


def diff_responses(resp_a, resp_b) -> dict[str, Any]:
    """Compare two httpx responses and return structured differences."""
    diffs: dict[str, Any] = {
        "status_changed": resp_a.status_code != resp_b.status_code,
        "old_status": resp_a.status_code,
        "new_status": resp_b.status_code,
        "header_changes": {},
        "value_changes": {},
    }
    # Header diff
    # Header diff (handles real httpx Headers and Mock dict objects)
    raw_a = getattr(resp_a.headers, "raw", None)
    raw_b = getattr(resp_b.headers, "raw", None)
    if raw_a is not None:
        headers_a = {k.decode() if isinstance(k, bytes) else k: v.decode() if isinstance(v, bytes) else v for k, v in raw_a}
    else:
        headers_a = dict(resp_a.headers)
    if raw_b is not None:
        headers_b = {k.decode() if isinstance(k, bytes) else k: v.decode() if isinstance(v, bytes) else v for k, v in raw_b}
    else:
        headers_b = dict(resp_b.headers)
    for k in headers_a:
        if k not in headers_b:
            diffs["header_changes"][k] = {"old": headers_a[k], "new": None}
    for k in headers_b:
        if k not in headers_a:
            diffs["header_changes"][k] = {"old": None, "new": headers_b[k]}
        elif headers_a[k] != headers_b[k]:
            diffs["header_changes"][k] = {"old": headers_a[k], "new": headers_b[k]}
    # JSON value diff (simplified)
    try:
        body_a = resp_a.json()
        body_b = resp_b.json()
        diffs["json_different"] = body_a != body_b
        diffs["value_changes"] = {"old": body_a, "new": body_b} if body_a != body_b else {}
        diffs["old_values"] = body_a if isinstance(body_a, dict) else {}
        diffs["new_values"] = body_b if isinstance(body_b, dict) else {}
    except Exception:
        diffs["json_different"] = False
        diffs["body_different"] = resp_a.text != resp_b.text
        diffs["old_values"] = {}
        diffs["new_values"] = {}
    return diffs
