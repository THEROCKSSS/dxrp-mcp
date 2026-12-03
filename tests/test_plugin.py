"""The Hermes portable package must stay valid and in step with the manifest."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "integrations" / "hermes"
PLUGIN = json.loads((PACKAGE / "plugin.json").read_text(encoding="utf-8"))
MCP = json.loads((PACKAGE / "mcp.json").read_text(encoding="utf-8"))


def test_plugin_manifest_schema_and_identity():
    assert PLUGIN["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    assert PLUGIN["name"] == "dxrp-mcp"
    assert PLUGIN["version"] == json.loads(
        (ROOT / "server.json").read_text(encoding="utf-8")
    )["version"]


def test_mcp_manifest_schema_and_server_match():
    assert MCP["$schema"] == "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"
    assert set(MCP["mcpServers"]) == set(
        PLUGIN["extensions"]["com.nousresearch.hermes"]["servers"]
    )
    server = MCP["mcpServers"]["dxrp"]
    assert server["type"] == "stdio"
    assert server["command"] == "dxrp-mcp"
    assert server["args"] == []
    assert server["env"] == {
        "DXRP_API_KEY": "${DXRP_API_KEY}",
        "DXRP_TENANT": "${DXRP_TENANT}",
    }
    assert PLUGIN["extensions"]["com.nousresearch.hermes"]["servers"]["dxrp"]["trust"] == "untrusted"
