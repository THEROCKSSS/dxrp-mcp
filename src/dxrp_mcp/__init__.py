"""The MCP package: one tool per DXRP API operation, on the official SDK."""

from __future__ import annotations

from .catalog import Catalog
from .server import VERSION, Runtime, build_server, doctor, serve

__all__ = ["VERSION", "Catalog", "Runtime", "build_server", "doctor", "serve"]
__version__ = VERSION
