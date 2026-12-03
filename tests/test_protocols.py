"""Protocol matrix: one server, both generations, in-process.

The legacy path is `initialize` (2025-11-25); the modern path is the stateless
`server/discover` handshake (2026-07-28). Both use the official SDK client.
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from mcp import ClientSession
from mcp.shared.memory import create_client_server_memory_streams

from dxrp_mcp.server import Runtime, build_server

CATALOG = json.loads((ROOT / "spec" / "tools.json").read_text(encoding="utf-8"))
ALL_SCOPES = {
    t["scope"] for g in CATALOG["groups"] for t in g["tools"] if t["scope"]
}


class FakeClient:
    api_key = "test"
    tenant = "test"
    base_url = "https://example.invalid"
    timeout = 1
    max_retries = 0

    def __init__(self):
        from dxrp_client._http import RateLimiter

        self.limiter = RateLimiter(rate=1000, per_seconds=1)

    def request(self, method, path, params=None, json=None, *, confirm=False, dry_run=False):
        if path == "/v1/identity/me":
            return {"tenantPermissions": {s: True for s in ALL_SCOPES}, "isApiKey": True}
        return {"items": [], "totalCount": 0}


async def _with_session(method: str):
    """Run one client session against a fresh server and return its results."""
    server = build_server(Runtime(client=FakeClient(), read_only=True))
    async with create_client_server_memory_streams() as (client_streams, server_streams):
        task = asyncio.create_task(
            server._lowlevel_server.run(
                server_streams[0],
                server_streams[1],
                server._lowlevel_server.create_initialization_options(),
            )
        )
        try:
            async with ClientSession(*client_streams) as session:
                if method == "initialize":
                    init = await session.initialize()
                    version = init.protocol_version
                else:
                    await session.discover()
                    version = session.protocol_version
                tools = await session.list_tools()
                result = await session.call_tool(
                    "dxrp_servers_get_all", {"page_size": 1}
                )
                return version, len(tools.tools), result.is_error
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


def test_initialize_handshake():
    version, tools, is_error = asyncio.run(_with_session("initialize"))
    assert version == "2025-11-25"
    assert tools == 115
    assert is_error is False


def test_discover_modern():
    version, tools, is_error = asyncio.run(_with_session("discover"))
    assert version == "2026-07-28"
    assert tools == 115
    assert is_error is False
