"""Breaking-change classification for APIDiff — categorises added/removed fields, type changes, and error-code shifts."""
from __future__ import annotations

from typing import Any


def classify_changes(diff: dict[str, Any]) -> dict[str, Any]:
    """Classify an API diff into breaking-change categories.

    Returns a dict with keys:
      - is_breaking: bool — whether any breaking change was detected
      - added_fields: list[str] — fields present in new response but not old
      - removed_fields: list[str] — fields present in old response but not new
      - type_changes: list[dict] — each has 'field', 'old_type', 'new_type'
      - error_code_shifts: list[dict] — each has 'old_code', 'new_code'
    """
    added_fields: list[str] = []
    removed_fields: list[str] = []
    type_changes: list[dict[str, str]] = []
    error_code_shifts: list[dict[str, int]] = []

    old_values: dict[str, Any] = diff.get("old_values", {}) if isinstance(diff.get("old_values"), dict) else {}
    new_values: dict[str, Any] = diff.get("new_values", {}) if isinstance(diff.get("new_values"), dict) else {}

    all_keys = set(old_values.keys()) | set(new_values.keys())

    for key in sorted(all_keys):
        in_old = key in old_values
        in_new = key in new_values

        if in_old and in_new:
            old_val = old_values[key]
            new_val = new_values[key]
            # Simple type comparison by class name
            old_type = type(old_val).__name__
            new_type = type(new_val).__name__
            if old_type != new_type:
                type_changes.append({
                    "field": key,
                    "old_type": old_type,
                    "new_type": new_type,
                })
        elif in_old and not in_new:
            removed_fields.append(key)
        elif not in_old and in_new:
            added_fields.append(key)

    # Check header/status changes from the top-level diff
    status_changed = diff.get("status_changed", False)
    old_status = diff.get("old_status", 0)
    new_status = diff.get("new_status", 0)

    if status_changed and isinstance(old_status, int) and isinstance(new_status, int):
        error_code_shifts.append({
            "old_code": old_status,
            "new_code": new_status,
        })

    is_breaking = bool(
        added_fields
        or removed_fields
        or type_changes
        or error_code_shifts
    )

    return {
        "is_breaking": is_breaking,
        "added_fields": added_fields,
        "removed_fields": removed_fields,
        "type_changes": type_changes,
        "error_code_shifts": error_code_shifts,
    }
