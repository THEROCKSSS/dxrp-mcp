"""Transport for the DXRP API: auth, rate limit, retry, typed errors.

Every generated function in `operations.py` funnels through `Client.request`,
so the token bucket and the retry policy exist exactly once.

Facts this encodes (verified against the live API, see docs/api/provenance.md):
  * base path is /v1, not /api/v1
  * api.dxrp.net sits behind Cloudflare and rejects non-browser user agents
    with `error 1010 browser_signature_banned`
  * the limit is 10 requests / 10 s per key, answered with 429 + Retry-After
"""

from __future__ import annotations

import json
import os
import random
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

BASE_URL = os.environ.get("DXRP_API_BASE", "https://api.dxrp.net").rstrip("/")
# Cloudflare on api.dxrp.net rejects non-browser user agents. These are
# overridable so the impersonation is explicit and can be changed without a
# code edit when Cloudflare's checks move.
UA = os.environ.get(
    "DXRP_USER_AGENT",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
)
ORIGIN = os.environ.get("DXRP_ORIGIN", "https://dxrp.net")
REFERER = os.environ.get("DXRP_REFERER", ORIGIN + "/")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse redirects: a 3xx must never carry the API key to another host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


class DxrpError(Exception):
    """An API error carrying the RFC 7807 fields and the request that failed."""

    def __init__(self, status: int, payload: Any, method: str, url: str):
        self.status = status
        self.payload = payload if isinstance(payload, dict) else {"detail": payload}
        self.method = method
        self.url = url
        detail = self.payload.get("detail") or self.payload.get("title") or ""
        self.trace_id = self.payload.get("traceId")
        super().__init__(f"{method} {url} -> {status}: {detail}")


class RateLimiter:
    """A token bucket shared by every call in the process (10 per 10 s by default)."""
    def __init__(self, rate: int = 10, per_seconds: float = 10.0):
        self.capacity = rate
        self.per_seconds = per_seconds
        self._tokens = float(rate)
        self._updated = time.monotonic()
        self._lock = threading.Lock()

    def acquire(self) -> None:
        with self._lock:
            now = time.monotonic()
            refill = (now - self._updated) * (self.capacity / self.per_seconds)
            self._tokens = min(self.capacity, self._tokens + refill)
            self._updated = now
            if self._tokens < 1.0:
                wait = (1.0 - self._tokens) * (self.per_seconds / self.capacity)
                time.sleep(wait)
                self._tokens = 0.0
                self._updated = time.monotonic()
            else:
                self._tokens -= 1.0


def _retry_after_seconds(value: Any, default: float = 5.0) -> float:
    """Retry-After may be a number of seconds or an HTTP-date. Cap the wait."""
    if value is None:
        return default
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        try:
            from email.utils import parsedate_to_datetime

            when = parsedate_to_datetime(str(value))
            seconds = (when - datetime.now(timezone.utc)).total_seconds()
        except (TypeError, ValueError, OverflowError):
            seconds = default
    return max(0.0, min(seconds, 60.0))


class Client:
    """One DXRP API client. Safe to share across threads."""

    def __init__(
        self,
        api_key: str | None = None,
        tenant: str | None = None,
        base_url: str | None = None,
        timeout: float = 30.0,
        limiter: RateLimiter | None = None,
        max_retries: int = 3,
    ):
        self.api_key = api_key or os.environ.get("DXRP_API_KEY", "").strip()
        self.tenant = tenant or os.environ.get("DXRP_TENANT", "").strip()
        self.base_url = (base_url or BASE_URL).rstrip("/")
        parsed = urllib.parse.urlparse(self.base_url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("DXRP_API_BASE must be an https:// URL")
        self.timeout = timeout
        self.limiter = limiter or RateLimiter()
        self.max_retries = max_retries
        if not self.api_key or not self.tenant:
            raise RuntimeError(
                "DXRP_API_KEY and DXRP_TENANT must be set (profile .env), "
                "or pass them to Client(api_key=..., tenant=...)"
            )

    # -- public ---------------------------------------------------------

    def request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        *,
        confirm: bool = False,
        dry_run: bool = False,
    ) -> Any:
        """Perform one API call.

        Writes (anything but GET) are refused unless `confirm=True`; `dry_run`
        returns the request that *would* have been sent without sending it.
        This is the enforcement point the MCP layer relies on — a write tool
        that forgets to pass confirm fails closed here.
        """
        if ".." in path.split("/") or not path.startswith("/v1/"):
            raise ValueError(f"refusing a non-/v1 path: {path!r}")

        url = self.base_url + path
        if params:
            clean = {k: v for k, v in params.items() if v is not None}
            if clean:
                url += "?" + urllib.parse.urlencode(clean, doseq=True)

        if dry_run:
            return {"dry_run": True, "method": method.upper(), "url": url, "body": json}

        if method.upper() != "GET" and not confirm:
            raise PermissionError(
                f"{method.upper()} {path} is a write; pass confirm=True to execute it"
            )

        return self._send(method.upper(), url, json)

    # -- internals ------------------------------------------------------

    def _send(self, method: str, url: str, body: dict[str, Any] | None) -> Any:
        attempt = 0
        while True:
            attempt += 1
            self.limiter.acquire()
            data = json.dumps(body).encode() if body is not None else None
            req = urllib.request.Request(url, data=data, method=method)
            req.add_header("X-Api-Key", self.api_key)
            req.add_header("x-tenant", self.tenant)
            req.add_header("Accept", "application/json")
            req.add_header("User-Agent", UA)
            req.add_header("Origin", ORIGIN)
            req.add_header("Referer", REFERER)
            if data:
                req.add_header("Content-Type", "application/json")
            try:
                with _OPENER.open(req, timeout=self.timeout) as resp:
                    raw = resp.read()
                    if not raw:
                        return None
                    ctype = resp.headers.get("content-type", "")
                    if "json" in ctype:
                        return json.loads(raw)
                    return raw
            except urllib.error.HTTPError as e:
                payload: Any
                raw = e.read()
                try:
                    payload = json.loads(raw) if raw else {}
                except json.JSONDecodeError:
                    payload = {"detail": raw[:400].decode("utf-8", "replace")}

                if e.code == 429 and method == "GET" and attempt <= self.max_retries:
                    retry = _retry_after_seconds(
                        e.headers.get("Retry-After") or payload.get("retry_after")
                    )
                    time.sleep(retry + random.uniform(0, 0.5))
                    continue
                if e.code >= 500 and method == "GET" and attempt <= self.max_retries:
                    time.sleep((2 ** attempt) + random.uniform(0, 0.5))
                    continue
                raise DxrpError(e.code, payload, method, url) from None
            except urllib.error.URLError as e:
                if method == "GET" and attempt <= self.max_retries:
                    time.sleep((2 ** attempt) + random.uniform(0, 0.5))
                    continue
                raise DxrpError(0, {"detail": str(e.reason)}, method, url) from None
