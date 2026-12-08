"""Tests for the SDK-based MCP server.

Tool registration and calls run in-process against a fake client. The real
process is exercised for the offline catalog and the fail-closed start.
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from tests._live import LIVE_CALL_REASON, live_skip

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from dxrp_mcp.server import Runtime, build_server

CATALOG = json.loads((ROOT / "spec" / "tools.json").read_text(encoding="utf-8"))
TOOLS = [t for g in CATALOG["groups"] for t in g["tools"]]
ALL_SCOPES = {t["scope"] for t in TOOLS if t["scope"]}
READ_TOOLS = sum(1 for t in TOOLS if t["access"] == "read")
SESSION_ONLY = sum(1 for t in TOOLS if t["session_only"])
UNVERIFIED_WRITES = sum(1 for t in TOOLS if t["access"] != "read" and t["scope"] is None)
READ_ONLY_VISIBLE = READ_TOOLS - SESSION_ONLY
WRITE_VISIBLE = len(TOOLS) - SESSION_ONLY - UNVERIFIED_WRITES


class FakeClient:
    """Answers identity/me with every scope and every other call with a stub."""

    api_key = "test"
    tenant = "test"
    base_url = "https://example.invalid"
    timeout = 1
    max_retries = 0

    def __init__(self):
        from dxrp_client._http import RateLimiter

        self.limiter = RateLimiter(rate=1000, per_seconds=1)
        self.sent = []

    def request(self, method, path, params=None, json=None, *, confirm=False, dry_run=False):
        self.sent.append((method, path, params, json))
        if path == "/v1/identity/me":
            return {"tenantPermissions": {s: True for s in ALL_SCOPES}, "isApiKey": True}
        if dry_run:
            return {"dry_run": True, "method": method, "url": path, "body": json}
        return {"items": [], "totalCount": 0}


def make_runtime(**kwargs) -> Runtime:
    return Runtime(client=FakeClient(), **kwargs)


READ_RT = make_runtime(read_only=True)
READ_MCP = build_server(READ_RT)
WRITE_RT = make_runtime(read_only=False)
WRITE_MCP = build_server(WRITE_RT)
FULL_RT = make_runtime(
    read_only=False, include_session_only=True, allow_unverified_scopes=True
)
FULL_MCP = build_server(FULL_RT)


# ---------------------------------------------------------------- catalog


def test_default_surface_is_read_only_and_fail_closed():
    tools = asyncio.run(READ_MCP.list_tools())
    assert len(tools) == READ_ONLY_VISIBLE
    names = {t.name for t in tools}
    assert len(names) == len(tools)
    assert "dxrp_platformaudit_list" not in names  # session-only
    assert "dxrp_factions_disband" not in names  # scope unknown
    assert all(t.annotations and t.annotations.read_only_hint for t in tools)


def test_write_tools_are_opt_in():
    tools = asyncio.run(WRITE_MCP.list_tools())
    assert len(tools) == WRITE_VISIBLE
    assert "dxrp_sanctions_pardon" in {t.name for t in tools}


def test_full_catalog_is_opt_in():
    assert len(asyncio.run(FULL_MCP.list_tools())) == len(TOOLS) == 333


def test_every_operation_id_is_exposed():
    inv = json.loads((ROOT / "spec" / "inventory.json").read_text(encoding="utf-8"))
    exposed = {t["operation_id"] for t in TOOLS}
    assert exposed == {o["operation_id"] for o in inv["operations"]}


def test_resources_and_prompts():
    assert {str(r.uri) for r in asyncio.run(READ_MCP.list_resources())} >= {
        "dxrp://catalog",
        "dxrp://openapi",
        "dxrp://players/online",
    }
    assert {p.name for p in asyncio.run(READ_MCP.list_prompts())} == {
        "who_is_online",
        "investigate_player",
    }
    contents = asyncio.run(READ_MCP.read_resource("dxrp://openapi"))
    assert contents and contents[0].content.startswith("openapi:")


# ---------------------------------------------------------------- writes


def test_write_requires_confirm():
    with pytest.raises(ToolError) as err:
        asyncio.run(
            WRITE_MCP.call_tool(
                "dxrp_sanctions_pardon",
                {"id": "00000000-0000-0000-0000-000000000000"},
            )
        )
    assert "confirm=true" in str(err.value)


def test_dry_run_previews_without_confirm():
    res = asyncio.run(
        WRITE_MCP.call_tool(
            "dxrp_sanctions_pardon",
            {"id": "00000000-0000-0000-0000-000000000000", "dry_run": True},
        )
    )
    assert not res.is_error
    assert '"dry_run": true' in res.content[0].text


def test_unknown_tool_is_refused():
    with pytest.raises(ToolError):
        asyncio.run(READ_MCP.call_tool("dxrp_does_not_exist", {}))


# ---------------------------------------------------------------- boundary


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("DXRP_API_KEY", "DXRP_TENANT")}
    env["PYTHONPATH"] = str(SRC)
    return subprocess.run(
        [sys.executable, "-m", "dxrp_mcp", *args],
        cwd=ROOT,
        check=False,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_process_refuses_to_serve_without_credentials():
    out = _run_cli()
    assert out.returncode == 2
    assert "DXRP_API_KEY" in out.stderr


def test_list_tools_defaults_to_read_only():
    out = _run_cli("--list-tools")
    assert out.returncode == 0, out.stderr
    body = json.loads(out.stdout)
    assert body["read_only"] is True
    assert body["count"] == READ_ONLY_VISIBLE


def test_list_tools_allow_writes():
    out = _run_cli("--list-tools", "--allow-writes")
    assert out.returncode == 0, out.stderr
    body = json.loads(out.stdout)
    assert body["read_only"] is False
    assert body["count"] == WRITE_VISIBLE


def test_list_tools_read_only_flag_honoured():
    out = _run_cli("--list-tools", "--read-only")
    assert out.returncode == 0, out.stderr
    body = json.loads(out.stdout)
    assert body["read_only"] is True
    assert body["count"] == READ_ONLY_VISIBLE


# ---------------------------------------------------------------- live

def test_live_calls_exist():
    """The live-call allowlist reason must be carried by real live-marked tests."""
    marked = [
        name
        for name, obj in globals().items()
        if name.startswith("test_")
        and any(getattr(mark, "name", "") == "live" for mark in getattr(obj, "pytestmark", []))
    ]
    assert len(marked) >= 2, f"expected at least 2 live calls, found {marked}"
    reasons = {
        mark.kwargs.get("reason")
        for name in marked
        for mark in getattr(globals()[name], "pytestmark", [])
        if mark.name == "skipif"
    }
    assert LIVE_CALL_REASON in reasons, f"live calls do not carry the allowlisted reason: {marked}"


@live_skip(LIVE_CALL_REASON)
def test_live_players_call():
    mcp = build_server(Runtime(read_only=True))
    res = asyncio.run(
        mcp.call_tool("dxrp_players_get_all", {"page_size": 3})
    )
    assert not res.is_error, res
    body = json.loads(res.content[0].text)
    assert "items" in body
    assert body["totalCount"] >= 1


@live_skip(LIVE_CALL_REASON)
def test_live_openapi_resource():
    mcp = build_server(Runtime(read_only=True))
    contents = asyncio.run(mcp.read_resource("dxrp://openapi"))
    assert contents[0].content.startswith("openapi:")
