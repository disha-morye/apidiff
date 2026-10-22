"""Tests for the report module."""
import json
import tempfile
from pathlib import Path
from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from apidiff.cli import main as cli
from apidiff.diff import diff_responses
from apidiff.report import report


def test_report_breaking():
    diff = {
        "status_changed": False,
        "old_values": {"a": 1},
        "new_values": {"a": 1, "b": 2},
    }
    classification = {
        "is_breaking": True,
        "added_fields": ["b"],
        "removed_fields": [],
        "type_changes": [],
        "error_code_shifts": [],
    }
    result = report(diff, classification)
    assert result["breaking"] is True
    assert result["details"]["added_fields"] == ["b"]


def test_report_non_breaking():
    diff = {"old_values": {}, "new_values": {}}
    classification = {
        "is_breaking": False,
        "added_fields": [],
        "removed_fields": [],
        "type_changes": [],
        "error_code_shifts": [],
    }
    result = report(diff, classification)
    assert result["breaking"] is False


def _make_resp(status, body):
    r = Mock()
    r.status_code = status
    r.headers = {}
    r.json = Mock(return_value=body)
    r.text = json.dumps(body)
    return r


def test_cli_table_output():
    resp_a = _make_resp(200, {"foo": "bar"})
    resp_b = _make_resp(200, {"foo": "bar", "baz": 1})
    diff = diff_responses(resp_a, resp_b)

    with tempfile.TemporaryDirectory() as tmp:
        diff_path = Path(tmp) / "diff.json"
        cls_path = Path(tmp) / "cls.json"
        diff_path.write_text(json.dumps(diff))
        cls_path.write_text(json.dumps({"is_breaking": True, "added_fields": ["baz"], "removed_fields": [], "type_changes": [], "error_code_shifts": []}))

        runner = CliRunner()
        result = runner.invoke(cli, ["report", "--diff", str(diff_path), "--classify", str(cls_path)])
        assert result.exit_code == 0
        assert "Breaking changes: YES" in result.output
        assert "Added fields: baz" in result.output


def test_cli_json_output():
    resp_a = _make_resp(200, {"foo": "bar"})
    resp_b = _make_resp(404, {"error": "not found"})
    diff = diff_responses(resp_a, resp_b)

    with tempfile.TemporaryDirectory() as tmp:
        diff_path = Path(tmp) / "diff.json"
        cls_path = Path(tmp) / "cls.json"
        diff_path.write_text(json.dumps(diff))
        cls_path.write_text(json.dumps({"is_breaking": True, "added_fields": [], "removed_fields": [], "type_changes": [], "error_code_shifts": [{"old_code": 200, "new_code": 404}]}))

        runner = CliRunner()
        result = runner.invoke(cli, ["report", "--diff", str(diff_path), "--classify", str(cls_path), "--format", "json"])
        assert result.exit_code == 0
        parsed = json.loads(result.output)
        assert parsed["breaking"] is True
        assert parsed["details"]["error_code_shifts"][0]["new_code"] == 404


def test_cli_missing_args():
    runner = CliRunner()
    result = runner.invoke(cli, ["report"])
    assert result.exit_code != 0