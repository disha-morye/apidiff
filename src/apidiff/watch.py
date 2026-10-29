"""Watch mode — poll both endpoints on interval, exit non-zero on regression."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional

import httpx

from apidiff.classify import classify_changes
from apidiff.diff import diff_responses
from apidiff.engine import RequestEngine
from apidiff.request_spec import ApiSet, load_request_spec

logger = logging.getLogger(__name__)


class Watcher:
    """Watch mode: periodically replay requests against two API versions and detect regressions."""

    def __init__(
        self,
        spec: ApiSet,
        interval: float = 30.0,
        timeout: float = 30.0,
        retries: int = 2,
        exit_on_regression: bool = True,
    ):
        self.spec = spec
        self.interval = interval
        self.timeout = timeout
        self.retries = retries
        self.exit_on_regression = exit_on_regression
        self.engine_a = RequestEngine(spec.version_a, timeout=timeout, retries=retries)
        self.engine_b = RequestEngine(spec.version_b, timeout=timeout, retries=retries)

    def check_once(self) -> List[Dict[str, Any]]:
        """Run one round of checks against all requests in the spec.
        Returns list of results, each with 'request_id', 'breaking', 'diff', 'classification'.
        """
        results: List[Dict[str, Any]] = []
        for req in self.spec.requests:
            req_dict = req.model_dump()
            try:
                resp_a = self.engine_a.replay(req_dict)
                resp_b = self.engine_b.replay(req_dict)
                diff = diff_responses(resp_a, resp_b)
                classification = classify_changes(diff)
                breaking = classification["is_breaking"]
                results.append(
                    {
                        "request_id": req.id,
                        "breaking": breaking,
                        "diff": diff,
                        "classification": classification,
                    }
                )
                if breaking:
                    logger.warning(
                        f"Regression detected for {req.id} ({req.method} {req.path})"
                    )
                else:
                    logger.info(f"No regression for {req.id} ({req.method} {req.path})")
            except httpx.RequestError as e:
                logger.error(f"Request {req.id} failed: {e}")
                results.append(
                    {
                        "request_id": req.id,
                        "breaking": True,
                        "error": str(e),
                    }
                )
        return results

    def has_regression(self, results: List[Dict[str, Any]]) -> bool:
        """Check if any result indicates a regression."""
        return any(r.get("breaking") for r in results)

    async def run_async(self, max_iterations: Optional[int] = None) -> int:
        """Run the watcher asynchronously.
        Returns 0 if no regressions, 1 if regression detected (and exit_on_regression=True).
        """
        iteration = 0
        while max_iterations is None or iteration < max_iterations:
            logger.info(f"Watch iteration {iteration + 1}")
            results = self.check_once()
            if self.has_regression(results):
                logger.error("Regression detected — exiting")
                return 1
            iteration += 1
            if max_iterations is None or iteration < max_iterations:
                await asyncio.sleep(self.interval)
        logger.info("Watch completed without regressions")
        return 0

    def run(self, max_iterations: Optional[int] = None) -> int:
        """Synchronous run wrapper."""
        return asyncio.run(self.run_async(max_iterations))


def load_spec_and_watch(
    spec_path: str,
    interval: float = 30.0,
    timeout: float = 30.0,
    retries: int = 2,
    max_iterations: Optional[int] = None,
    exit_on_regression: bool = True,
) -> int:
    """Convenience function to load spec and run watch mode."""
    spec = load_request_spec(spec_path)
    watcher = Watcher(
        spec,
        interval=interval,
        timeout=timeout,
        retries=retries,
        exit_on_regression=exit_on_regression,
    )
    return watcher.run(max_iterations=max_iterations)