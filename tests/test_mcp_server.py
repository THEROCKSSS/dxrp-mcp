"""End-to-end tests for the MCP server, over the real stdio transport.

Spawns `python -m dxrp_mcp` and speaks newline-delimited JSON-RPC to it, the way
a client does. No SDK is involved on either side.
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


class McpProcess:
    def __init__(self, read_only: bool = False):
        env = dict(os.environ)
        env["PYTHONPATH"] = str(SRC)
        cmd = [sys.executable, "-m", "dxrp_mcp"]
        if read_only:
            cmd.append("--read-only")
        self.proc = subprocess.Popen(
            cmd,
            cwd=ROOT,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self._id = 0

    def send(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        msg = {"jsonrpc": "2.0", "id": self._id, "method": method}
        if params is not None:
            msg["params"] = params
        assert self.proc.stdin and self.proc.stdout
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        assert line, f"server closed the stream (stderr: {self.proc.stderr.read() if self.proc.stderr else ''})"
        return json.loads(line)

    def notify(self, method: str) -> None:
        assert self.proc.stdin
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method}) + "\n")
        self.proc.stdin.flush()

    def close(self) -> None:
        if self.proc.stdin:
            self.proc.stdin.close()
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:  # pragma: no cover
            self.proc.kill()


@pytest.fixture(scope="module")
def mcp():
    p = McpProcess()
    yield p
    p.close()


def test_initialize(mcp):
    r = mcp.send("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "pytest"}})
    info = r["result"]["serverInfo"]
    assert info["name"] == "dxrp-mcp"
    mcp.notify("notifications/initialized")


def test_tools_list_covers_every_operation(mcp):
    r = mcp.send("tools/list")
    tools = r["result"]["tools"]
    assert len(tools) == 333, f"expected 333 tools, got {len(tools)}"
    names = [t["name"] for t in tools]
    assert len(names) == len(set(names))
    by_name = {t["name"]: t for t in tools}
    roster = by_name["dxrp_players_get_all"]
    assert roster["annotations"]["readOnlyHint"] is True
    assert roster["annotations"]["destructiveHint"] is False
    ban = by_name["dxrp_sanctions_pardon"]
    assert ban["annotations"]["readOnlyHint"] is False
    assert "confirm" in ban["inputSchema"]["required"]


def test_every_operation_id_is_exposed():
    """The tool names in the catalog must cover spec/inventory.json exactly."""
    inv = json.loads((ROOT / "spec" / "inventory.json").read_text(encoding="utf-8"))
    tools = json.loads((ROOT / "spec" / "tools.json").read_text(encoding="utf-8"))
    exposed = {t["operation_id"] for g in tools["groups"] for t in g["tools"]}
    assert exposed == {o["operation_id"] for o in inv["operations"]}


def test_resources_and_prompts(mcp):
    resources = mcp.send("resources/list")["result"]["resources"]
    assert {r["uri"] for r in resources} >= {"dxrp://catalog", "dxrp://players/online"}
    prompts = mcp.send("prompts/list")["result"]["prompts"]
    assert {p["name"] for p in prompts} == {"who_is_online", "investigate_player"}


def test_write_tool_refuses_without_confirm(mcp):
    """The guard is local: it must answer before any network call."""
    r = mcp.send(
        "tools/call",
        {"name": "dxrp_sanctions_pardon", "arguments": {"id": "00000000-0000-0000-0000-000000000000"}},
    )
    assert r["result"].get("isError") is True
    assert "confirm=true" in r["result"]["content"][0]["text"]


def test_unknown_tool_is_refused(mcp):
    r = mcp.send("tools/call", {"name": "dxrp_does_not_exist", "arguments": {}})
    assert r["result"].get("isError") is True


def test_read_only_mode_hides_writes():
    p = McpProcess(read_only=True)
    try:
        p.send("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "pytest"}})
        tools = p.send("tools/list")["result"]["tools"]
        assert all(t["annotations"]["readOnlyHint"] for t in tools)
        assert len(tools) == 151
    finally:
        p.close()


live = pytest.mark.skipif(
    os.environ.get("DXRP_LIVE") != "1" or not os.environ.get("DXRP_API_KEY"),
    reason="set DXRP_LIVE=1 and DXRP_API_KEY/DXRP_TENANT to run live calls",
)


@live
def test_live_players_call(mcp):
    r = mcp.send("tools/call", {"name": "dxrp_players_get_all", "arguments": {"page_size": 3}})
    assert not r["result"].get("isError"), r["result"]
    body = json.loads(r["result"]["content"][0]["text"])
    assert "items" in body
    assert body["totalCount"] >= 1


@live
def test_live_who_is_online_resource(mcp):
    r = mcp.send("resources/read", {"uri": "dxrp://players/online"})
    body = json.loads(r["result"]["contents"][0]["text"])
    assert "items" in body
