"""Request engine – replay, retries, auth headers, timeouts."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import httpx

logger = logging.getLogger(__name__)


class RequestEngine:
    """Core engine for replaying requests against two API versions."""

    def __init__(self, base_url: str, timeout: float = 30.0, retries: int = 2):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self._session: Optional[httpx.Client] = None

    @property
    def session(self) -> httpx.Client:
        if self._session is None:
            self._session = httpx.Client(timeout=self.timeout)
        return self._session

    def replay(self, req: Dict[str, Any]) -> Dict[str, Any]:
        """Send a single request and return the response."""
        url = f"{self.base_url}{req['path']}"
        headers = {}
        if req.get("headers"):
            headers.update(req["headers"])

        # Apply auth if specified
        if req.get("auth"):
            auth_header = req["auth"].get("token") or req["auth"].get("key")
            if auth_header:
                headers["Authorization"] = f"{auth_header}: {req['auth'].get('secret', '')}"

        resp = self.session.request(
            method=req["method"],
            url=url,
            headers=headers,
            timeout=self.timeout,
        )
        logger.info(f"Replayed {req['method']} {url} -> {resp.status_code}")
        return resp

    def replay_batch(self, requests: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Replay multiple requests sequentially."""
        results = []
        for req in requests:
            result = self.replay(req)
            results.append(result)
        return results

    def retry_with_backoff(self, func, *args, **kwargs) -> Any:
        """Simple retry wrapper with exponential backoff."""
        import time

        for attempt in range(1, self.retries + 1):
            try:
                return func(*args, **kwargs)
            except httpx.RequestError as e:
                if attempt == self.retries:
                    raise
                wait = 2 ** attempt  # exponential backoff
                logger.warning(f"Attempt {attempt} failed: {e}. Retrying in {wait}s...")
                time.sleep(wait)

# Convenience factory
engine = RequestEngine(base_url="https://api.example.com/v1", timeout=30.0, retries=2)
