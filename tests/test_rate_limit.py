"""The token bucket is process-wide: parallel callers must share it."""

from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from dxrp_client._http import RateLimiter


def test_parallel_callers_share_one_bucket():
    limiter = RateLimiter(rate=4, per_seconds=0.4)
    started = time.monotonic()
    with ThreadPoolExecutor(max_workers=12) as pool:
        list(pool.map(lambda _: limiter.acquire(), range(12)))
    elapsed = time.monotonic() - started
    # 4 immediate tokens, then 8 waits of ~0.1 s each.
    assert elapsed >= 0.7, f"bucket did not throttle: {elapsed:.2f}s"
    assert elapsed < 10.0, f"bucket over-throttled: {elapsed:.2f}s"
