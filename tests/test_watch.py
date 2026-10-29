"""Tests for the watch module."""
import pytest
from unittest.mock import Mock, patch

from apidiff.request_spec import ApiSet, RequestSpec
from apidiff.watch import Watcher


def _make_spec(version_a="http://a.example.com", version_b="http://b.example.com"):
    return ApiSet(
        name="test-api",
        version_a=version_a,
        version_b=version_b,
        requests=[
            RequestSpec(id="users", method="GET", path="/users"),
            RequestSpec(id="health", method="GET", path="/health"),
        ],
    )


def _make_resp(status=200, body=None):
    r = Mock()
    r.status_code = status
    r.headers = {}
    r.json = Mock(return_value=body or {})
    r.text = "{}"
    return r


def test_watcher_check_once_no_regression():
    spec = _make_spec()
    watcher = Watcher(spec, interval=0.1)
    resp = _make_resp(200, {"ok": True})
    with patch.object(watcher.engine_a, "replay", return_value=resp), \
         patch.object(watcher.engine_b, "replay", return_value=resp):
        results = watcher.check_once()
    assert len(results) == 2
    assert all(not r["breaking"] for r in results)


def test_watcher_check_once_with_regression():
    spec = _make_spec()
    watcher = Watcher(spec, interval=0.1)
    resp_a = _make_resp(200, {"foo": "bar"})
    resp_b = _make_resp(200, {"foo": "bar", "baz": 1})
    with patch.object(watcher.engine_a, "replay", return_value=resp_a), \
         patch.object(watcher.engine_b, "replay", return_value=resp_b):
        results = watcher.check_once()
    breaking = [r for r in results if r["breaking"]]
    assert len(breaking) >= 1


def test_watcher_has_regression():
    watcher = Watcher(_make_spec(), interval=0.1)
    assert watcher.has_regression([]) is False
    assert watcher.has_regression([{"breaking": False}]) is False
    assert watcher.has_regression([{"breaking": False}, {"breaking": True}]) is True


def test_watcher_run_no_regression():
    spec = _make_spec()
    watcher = Watcher(spec, interval=0.01)
    resp = _make_resp(200, {"ok": True})
    with patch.object(watcher.engine_a, "replay", return_value=resp), \
         patch.object(watcher.engine_b, "replay", return_value=resp):
        exit_code = watcher.run(max_iterations=2)
    assert exit_code == 0


def test_watcher_run_with_regression():
    spec = _make_spec()
    watcher = Watcher(spec, interval=0.01)
    resp_a = _make_resp(200, {"foo": "bar"})
    resp_b = _make_resp(404, {"error": "not found"})
    with patch.object(watcher.engine_a, "replay", return_value=resp_a), \
         patch.object(watcher.engine_b, "replay", return_value=resp_b):
        exit_code = watcher.run(max_iterations=2)
    assert exit_code == 1
