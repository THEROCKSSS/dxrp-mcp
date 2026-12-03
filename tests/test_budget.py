"""The default listing must stay inside the documented budget."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from dxrp_mcp.catalog import Catalog

BUDGET_BYTES = 120_000


def _payload(catalog: Catalog, **kwargs) -> bytes:
    tools = catalog.visible(None, **kwargs)
    return json.dumps(
        [catalog.describe(tool) for tool in tools],
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def test_read_only_listing_is_under_budget():
    catalog = Catalog()
    body = _payload(catalog, read_only=True)
    assert len(body) < BUDGET_BYTES, f"{len(body)} bytes exceeds {BUDGET_BYTES}"


def test_write_and_full_listings_are_larger():
    catalog = Catalog()
    read_only = _payload(catalog, read_only=True)
    writes = _payload(catalog, read_only=False)
    full = _payload(
        catalog,
        read_only=False,
        include_session_only=True,
        allow_unverified_scopes=True,
    )
    assert len(writes) > len(read_only)
    assert len(full) > len(writes)
