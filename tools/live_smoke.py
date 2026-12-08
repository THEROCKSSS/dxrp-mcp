"""Manual, read-only smoke of the MCP tool surface against the TEST tenant.

This is the script the `live-smoke` workflow runs. It is deliberately hard to
run by accident: it requires `DXRP_LIVE=1`, `DXRP_SMOKE=1` and
`DXRP_SMOKE_NETWORK=test`, so neither the offline CI nor a production shell can
start it. It never calls a write tool and never prints the key.

Why only public tools: a DXRP API key's `tenantPermissions` map currently comes
back empty, and the server's scope gate (correctly) hides every scoped tool. A
TEST key therefore exposes the public surface only. This smoke asserts that
surface works end to end, and reports the hidden-scope trap instead of failing
as if the tools were broken. Scoped-tool coverage needs a key whose
`tenantPermissions` map is populated.
"""

from __future__ import annotations

import asyncio
import json
import os

from dxrp_client._http import Client, DxrpError
from dxrp_mcp.server import Runtime, build_server

# Public tools (scope == ""), present for any valid key. Each is a GET and
# takes no parameters, so the smoke cannot touch tenant data or a write path.
TOOLS: list[tuple[str, dict]] = [
    ("dxrp_public_get_player_count", {}),
    ("dxrp_public_get_servers", {}),
    ("dxrp_public_get_announcements", {}),
    ("dxrp_publicchangelog_get_changelog", {}),
    ("dxrp_publicgames_tags", {}),
]

GUARD_VARS = ("DXRP_LIVE", "DXRP_SMOKE", "DXRP_SMOKE_NETWORK", "DXRP_API_KEY", "DXRP_TENANT")


def _guard() -> None:
    """Refuse unless this is an explicitly manual TEST run."""
    missing = [name for name in GUARD_VARS if not os.environ.get(name)]
    if missing:
        raise SystemExit(
            "refusing: the TEST smoke needs "
            + ", ".join(missing)
            + ". Run it through the live-smoke workflow, or set DXRP_LIVE=1, "
            "DXRP_SMOKE=1 and DXRP_SMOKE_NETWORK=test with the TEST key."
        )
    if os.environ["DXRP_SMOKE_NETWORK"].strip().lower() != "test":
        raise SystemExit(
            "refusing: DXRP_SMOKE_NETWORK must be 'test'. This script is the "
            "TEST-tenant smoke; it must never be pointed at production."
        )


def _summarise(text: str) -> str:
    """A small, PII-free description of a tool result."""
    try:
        data = json.loads(text)
    except ValueError:
        return text.strip().replace("\n", " ")[:100]
    if isinstance(data, list):
        return f"list of {len(data)}"
    if isinstance(data, dict):
        items = data.get("items")
        if isinstance(items, list):
            return f"page of {len(items)} (total {data.get('totalCount', len(items))})"
        keys = ", ".join(str(key) for key in list(data)[:6])
        return f"object with keys: {keys}" if keys else "empty object"
    return type(data).__name__


def _identity(client: Client) -> str:
    """Prove the key is valid and the tenant matches the key's own role."""
    me = client.request("GET", "/v1/identity/me")
    roles = me.get("roles") or []
    prefix = str(roles[0]).split(":", 1)[0] if roles else ""
    if not me.get("isApiKey"):
        raise SystemExit("identity/me did not report an API key")
    if prefix != os.environ["DXRP_TENANT"]:
        raise SystemExit(
            "tenant mismatch: DXRP_TENANT is not the prefix of roles[0]. "
            "Use the TEST network's tenant uuid, not the key's display name."
        )
    perms = me.get("tenantPermissions") or {}
    if not perms:
        return (
            "key valid; tenant matches; tenantPermissions is empty, so only "
            "public tools are visible (known DXRP permission-read trap)"
        )
    return f"key valid; tenant matches; {len(perms)} permission(s) reported"


async def _run() -> int:
    client = Client()
    print("TEST tenant smoke — read-only public tools only")
    try:
        print(f"ok   identity  {_identity(client)}")
    except (DxrpError, SystemExit) as exc:
        print(f"FAIL identity  {exc}")
        return 1

    runtime = Runtime(read_only=True)
    visible = {tool["name"] for tool in runtime.visible}
    hidden = [name for name, _ in TOOLS if name not in visible]
    print(f"     visible tools: {len(visible)} (read-only)")
    if hidden:
        print(
            "FAIL visibility  expected public tool(s) not visible: "
            + ", ".join(hidden)
            + " — check the catalog's public entries, not the key's scopes"
        )
        return 1

    mcp = build_server(runtime)
    failures = 0
    for name, arguments in TOOLS:
        try:
            result = await mcp.call_tool(name, arguments)
        except Exception as exc:  # noqa: BLE001 - any failure must name this tool
            failures += 1
            print(f"FAIL {name}  {exc}")
            continue
        if getattr(result, "is_error", False):
            failures += 1
            content = getattr(result, "content", None) or []
            text = getattr(content[0], "text", "tool returned an error") if content else "tool returned an error"
            print(f"FAIL {name}  {text[:160]}")
            continue
        content = getattr(result, "content", None) or []
        text = getattr(content[0], "text", "") if content else ""
        if not text:
            failures += 1
            print(f"FAIL {name}  tool returned no text content (input_required?)")
            continue
        print(f"ok   {name}  {_summarise(text)}")

    print(
        "\nTroubleshooting: check the TEST key + tenant pair, the 10 req/10 s "
        "budget, and that the tools are the public GETs above. This workflow "
        "never uses production credentials and never calls a write."
    )
    return 1 if failures else 0


def main() -> int:
    _guard()
    return asyncio.run(_run())


if __name__ == "__main__":
    raise SystemExit(main())
