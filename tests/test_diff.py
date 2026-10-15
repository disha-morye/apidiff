"""Tests for diff module."""
import pytest
from apidiff.diff import diff_responses
from unittest.mock import Mock


def test_diff_status_code_match():
    """Test when status codes match."""
    resp_a = Mock()
    resp_a.status_code = 200
    resp_a.headers = {}
    resp_a.json = Mock(return_value={"foo": "bar"})
    resp_a.text = "{\"foo\": \"bar\"}"

    resp_b = Mock()
    resp_b.status_code = 200
    resp_b.headers = {}
    resp_b.json = Mock(return_value={"foo": "bar"})
    resp_b.text = "{\"foo\": \"bar\"}"

    result = diff_responses(resp_a, resp_b)
    assert result["status_changed"] is False


def test_diff_status_code_changed():
    """Test when status codes differ."""
    resp_a = Mock()
    resp_a.status_code = 200
    resp_a.headers = {}
    resp_a.json = Mock(return_value={})
    resp_a.text = ""

    resp_b = Mock()
    resp_b.status_code = 404
    resp_b.headers = {}
    resp_b.json = Mock(return_value={})
    resp_b.text = ""

    result = diff_responses(resp_a, resp_b)
    assert result["status_changed"] is True
    assert result["old_status"] == 200
    assert result["new_status"] == 404


def test_diff_headers():
    """Test header diffing."""
    from httpx import Headers

    resp_a = Mock()
    resp_a.status_code = 200
    resp_a.headers = Headers({"X-Custom": "value-a", "Content-Type": "application/json"})
    resp_a.json = Mock(return_value={})
    resp_a.text = ""

    resp_b = Mock()
    resp_b.status_code = 200
    resp_b.headers = Headers({"X-Custom": "value-b", "Server": "nginx/1.0"})
    resp_b.json = Mock(return_value={})
    resp_b.text = ""

    result = diff_responses(resp_a, resp_b)
    assert result["header_changes"]["X-Custom"]["old"] == "value-a"
    assert result["header_changes"]["X-Custom"]["new"] == "value-b"
    assert result["header_changes"]["Content-Type"]["old"] == "application/json"
    assert result["header_changes"]["Content-Type"]["new"] is None
    assert result["header_changes"]["Server"]["old"] is None
    assert result["header_changes"]["Server"]["new"] == "nginx/1.0"
