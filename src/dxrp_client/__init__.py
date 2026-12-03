"""Typed DXRP API client.

    from dxrp_client import Client
    from dxrp_client import operations as ops

    c = Client()                       # reads DXRP_API_KEY / DXRP_TENANT
    page = ops.players_get_all(c, page_size=5)
    player = ops.players_get(c, "7656119…")
"""

from __future__ import annotations

from ._http import BASE_URL, Client, DxrpError, RateLimiter
from . import models, operations

__all__ = ["BASE_URL", "Client", "DxrpError", "RateLimiter", "models", "operations"]
__version__ = "0.1.0"
