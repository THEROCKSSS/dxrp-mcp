"""The MCP package: a stdio server exposing one tool per DXRP API operation."""

from __future__ import annotations

from .catalog import Catalog
from .server import VERSION, Server, serve

__all__ = ["VERSION", "Catalog", "Server", "serve"]
__version__ = VERSION
