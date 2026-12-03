"""Tests for the MCP server.

The JSON-RPC behaviour runs in-process against a fake client, so the suite needs
no credentials and no network. The real process is exercised for the two things
that only exist at the boundary: the offline catalog and the fail-closed start.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from dxrp_mcp.server import Server

CATALOG = json.loads((ROOT / "spec" / "tools.json").read_text(encoding="utf-8"))
TOOLS = [t for g in CATALOG["groups"] for t in g["tools"]]
ALL_SCOPES = {t["scope"] for t in TOOLS if t["scope"]}
READ_TOOLS = sum(1 for t in TOOLS if t["access"] == "read")
SESSION_ONLY = sum(1 for t in TOOLS if t["session_only"])
UNVERIFIED_WRITES = sum(1 for t in TOOLS if t["access"] != "read" and t["scope"] is None)
DEFAULT_VISIBLE = len(TOOLS) - SESSION_ONLY - UNVERIFIED_WRITES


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
            return {"tenantPermissions": {s: True for s in ALL_SCOPES}}
        if dry_run:
            return {"dry_run": True, "method": method, "url": path, "body": json}
        return {"items": [], "totalCount": 0}


def make_server(**kwargs) -> Server:
    return Server(client=FakeClient(), **kwargs)


def call(server: Server, method: str, params: dict | None = None) -> dict:
    return server.handle({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}})


def test_initialize():
    server = make_server()
    info = call(server, "initialize")["result"]["serverInfo"]
    assert info["name"] == "dxrp-mcp"


def test_tools_list_is_fail_closed():
    tools = call(make_server(), "tools/list")["result"]["tools"]
    assert len(tools) == DEFAULT_VISIBLE
    names = [t["name"] for t in tools]
    assert len(names) == len(set(names))
    assert "dxrp_platformaudit_list" not in names  # session-only
    assert "dxrp_factions_disband" not in names  # scope unknown


def test_full_catalog_is_opt_in():
    server = make_server(include_session_only=True, allow_unverified_scopes=True)
    assert len(call(server, "tools/list")["result"]["tools"]) == len(TOOLS) == 333


def test_every_operation_id_is_exposed():
    inv = json.loads((ROOT / "spec" / "inventory.json").read_text(encoding="utf-8"))
    exposed = {t["operation_id"] for t in TOOLS}
    assert exposed == {o["operation_id"] for o in inv["operations"]}


def test_resources_and_prompts():
    server = make_server()
    resources = {r["uri"] for r in call(server, "resources/list")["result"]["resources"]}
    assert resources >= {"dxrp://catalog", "dxrp://openapi", "dxrp://players/online"}
    prompts = {p["name"] for p in call(server, "prompts/list")["result"]["prompts"]}
    assert prompts == {"who_is_online", "investigate_player"}


def test_read_only_mode_hides_writes():
    tools = call(make_server(read_only=True), "tools/list")["result"]["tools"]
    assert all(t["annotations"]["readOnlyHint"] for t in tools)
    assert len(tools) == READ_TOOLS - SESSION_ONLY


def test_write_tool_refuses_without_confirm():
    r = call(
        make_server(),
        "tools/call",
        {"name": "dxrp_sanctions_pardon", "arguments": {"id": "00000000-0000-0000-0000-000000000000"}},
    )
    assert r["result"].get("isError") is True
    assert "confirm=true" in r["result"]["content"][0]["text"]


def test_write_tool_dry_run_previews_without_confirm():
    r = call(
        make_server(),
        "tools/call",
        {
            "name": "dxrp_sanctions_pardon",
            "arguments": {"id": "00000000-0000-0000-0000-000000000000", "dry_run": True},
        },
    )
    assert not r["result"].get("isError"), r["result"]
    assert '"dry_run": true' in r["result"]["content"][0]["text"]


def test_unknown_tool_is_refused():
    r = call(make_server(), "tools/call", {"name": "dxrp_does_not_exist", "arguments": {}})
    assert r["result"].get("isError") is True


def test_process_refuses_to_serve_without_credentials():
    env = {k: v for k, v in os.environ.items() if k not in ("DXRP_API_KEY", "DXRP_TENANT")}
    env["PYTHONPATH"] = str(SRC)
    out = subprocess.run(
        [sys.executable, "-m", "dxrp_mcp"],
        cwd=ROOT,
        check=False,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert out.returncode == 2
    assert "DXRP_API_KEY" in out.stderr


def test_list_tools_works_without_credentials():
    env = {k: v for k, v in os.environ.items() if k not in ("DXRP_API_KEY", "DXRP_TENANT")}
    env["PYTHONPATH"] = str(SRC)
    out = subprocess.run(
        [sys.executable, "-m", "dxrp_mcp", "--list-tools"],
        cwd=ROOT,
        check=False,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout)["count"] == DEFAULT_VISIBLE


def test_list_tools_read_only_honours_the_flag():
    env = {k: v for k, v in os.environ.items() if k not in ("DXRP_API_KEY", "DXRP_TENANT")}
    env["PYTHONPATH"] = str(SRC)
    out = subprocess.run(
        [sys.executable, "-m", "dxrp_mcp", "--list-tools", "--read-only"],
        cwd=ROOT,
        check=False,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert out.returncode == 0, out.stderr
    body = json.loads(out.stdout)
    assert body["read_only"] is True
    assert body["count"] == READ_TOOLS - SESSION_ONLY


live = pytest.mark.skipif(
    os.environ.get("DXRP_LIVE") != "1"
    or not os.environ.get("DXRP_API_KEY")
    or not os.environ.get("DXRP_TENANT"),
    reason="set DXRP_LIVE=1 and DXRP_API_KEY/DXRP_TENANT to run live calls",
)


@live
def test_live_players_call():
    server = Server()
    r = call(
        server,
        "tools/call",
        {"name": "dxrp_players_get_all", "arguments": {"page_size": 3}},
    )
    assert not r["result"].get("isError"), r["result"]
    body = json.loads(r["result"]["content"][0]["text"])
    assert "items" in body
    assert body["totalCount"] >= 1


@live
def test_live_who_is_online_resource():
    server = Server()
    r = call(server, "resources/read", {"uri": "dxrp://players/online"})
    body = json.loads(r["result"]["contents"][0]["text"])
    assert "items" in body


@live
def test_live_openapi_resource():
    server = Server()
    r = call(server, "resources/read", {"uri": "dxrp://openapi"})
    body = r["result"]["contents"][0]["text"]
    assert body.startswith("openapi:")
