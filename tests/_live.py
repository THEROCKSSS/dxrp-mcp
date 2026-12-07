"""Shared definitions for the live-API tests.

The skip reason strings are contract, not prose: `tests/skip_allowlist.json` matches
them byte for byte, so they are defined once here and imported by every test module.
A reason typed twice is a reason that drifts.
"""

from __future__ import annotations

import os

import pytest

# Must stay byte-identical to the `reason` fields in tests/skip_allowlist.json.
LIVE_REASON = "set DXRP_LIVE=1 and DXRP_API_KEY/DXRP_TENANT to run live checks"
LIVE_CALL_REASON = "set DXRP_LIVE=1 and DXRP_API_KEY/DXRP_TENANT to run live calls"


def live_enabled() -> bool:
    return (
        os.environ.get("DXRP_LIVE") == "1"
        and bool(os.environ.get("DXRP_API_KEY"))
        and bool(os.environ.get("DXRP_TENANT"))
    )


def live_skip(reason: str):
    """Skip unless the live environment is configured, and carry the `live` marker.

    Stacking the marker here means `pytest -m live` selects exactly these tests and
    nobody has to remember to add it beside the skipif.
    """
    # Evaluated at import (decoration) time, like the previous skipif: no fixture can
    # change it later. Use `pytest.mark.skipif("...")` if call-time evaluation ever
    # becomes necessary.
    skipif = pytest.mark.skipif(not live_enabled(), reason=reason)

    def apply(func):
        return skipif(pytest.mark.live(func))

    return apply
