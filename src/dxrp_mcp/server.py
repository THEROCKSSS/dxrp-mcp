"""The DXRP MCP server, built on the official MCP Python SDK.

One tool per API operation, generated from `spec/tools.json`. The SDK owns the
protocol (streamable HTTP and stdio, including revision negotiation); this module
owns the catalog, the scope gate and the write guard.

Read-only by default: write tools appear only when the caller passes
`--allow-writes`, and every write still needs `confirm=true` (or `dry_run=true`
to preview).
"""

from __future__ import annotations

import json
import keyword
import sys
from pathlib import Path
from typing import Annotated, Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from dxrp_client import Client, DxrpError
from dxrp_client import operations as ops

from .catalog import Catalog, _snake

VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parent.parent.parent
INSTRUCTIONS = (
    "Tools map one-to-one onto DXRP API operations. Reads are safe. Writes are "
    "hidden by default; when enabled they still need confirm=true, and "
    "dry_run=true previews the request without sending it."
)


def _render(payload: Any) -> str:
    if payload is None:
        return "null"
    return json.dumps(payload, indent=2, ensure_ascii=False)


class Runtime:
    """Catalog, credentials, scope gate and dispatch for one server process."""

    def __init__(
        self,
        client: Client | None = None,
        read_only: bool = True,
        include_session_only: bool = False,
        allow_unverified_scopes: bool = False,
        toolsets: set[str] | None = None,
        offline: bool = False,
    ):
        self.catalog = Catalog()
        self.client = client
        if self.client is None and not offline:
            self.client = Client()
        self.read_only = read_only
        self.me = self._identity() if self.client else None
        self.granted: set[str] | None = None
        if self.me is not None:
            perms = self.me.get("tenantPermissions") or {}
            if not isinstance(perms, dict):
                raise TypeError(
                    "GET /v1/identity/me did not report tenantPermissions; refusing "
                    "to list tools without a scope set"
                )
            self.granted = set(perms)
        self.visible = self.catalog.visible(
            self.granted,
            read_only=read_only,
            include_session_only=include_session_only,
            allow_unverified_scopes=allow_unverified_scopes,
        )
        if toolsets:
            self.visible = [t for t in self.visible if t["group_slug"] in toolsets]

    def _identity(self) -> dict:
        return ops.identity_get_me(self.client) or {}  # type: ignore[arg-type]

    def invoke(self, name: str, args: dict[str, Any]) -> str:
        tool = self.catalog.get(name)
        if not tool or tool not in self.visible:
            raise ToolError(f"No such tool: {name}")

        confirm = args.pop("confirm", False) is True
        dry_run = args.pop("dry_run", False) is True
        is_write = tool["access"] != "read"
        if is_write and not (confirm or dry_run):
            raise ToolError(
                f"{name} is a write. Re-send with confirm=true "
                "(add dry_run=true to preview the request)."
            )
        if self.client is None:
            raise ToolError(
                "No credentials: set DXRP_API_KEY and DXRP_TENANT in the environment "
                "(or the Hermes profile .env) and restart the server."
            )

        fn_name = self.catalog.client_map.get(tool["operation_id"])
        if not fn_name or not hasattr(ops, fn_name):
            raise ToolError(f"Tool {name} has no generated function")

        kwargs: dict[str, Any] = {}
        for p in self.catalog.params.get(tool["operation_id"], []):
            key = _snake(p["name"])
            if key in args and args[key] is not None:
                kwargs[key] = args[key]
        try:
            fn = getattr(ops, fn_name)
            if is_write:
                payload = fn(self.client, confirm=confirm, dry_run=dry_run, **kwargs)
            else:
                payload = fn(self.client, **kwargs)
        except TypeError as e:
            raise ToolError(f"bad arguments for {name}: {e}") from e
        except DxrpError as e:
            extra = f"\ntraceId {e.trace_id}" if e.trace_id else ""
            raise ToolError(f"{e}{extra}") from e
        except PermissionError as e:
            raise ToolError(str(e)) from e
        except Exception as e:
            raise ToolError(f"{type(e).__name__}: {e}") from e
        return _render(payload)

    # -- resources ------------------------------------------------------

    def read_resource(self, uri: str) -> str:
        if uri == "dxrp://catalog":
            return (ROOT / "spec" / "tools.json").read_text(encoding="utf-8")
        if uri == "dxrp://openapi":
            return (ROOT / "spec" / "openapi.yaml").read_text(encoding="utf-8")
        if uri == "dxrp://players/online":
            return _render(ops.players_get_all(self.client, online_only=True, page_size=50))
        if uri == "dxrp://servers":
            return _render(ops.servers_get_all(self.client))
        raise ToolError(f"Unknown resource: {uri}")

    def prompt(self, name: str, args: dict[str, Any]) -> str:
        if name == "who_is_online":
            return (
                "Use dxrp_players_get_all with online_only=true and dxrp_servers_get_all. "
                "Report how many are online, per server, and name them."
            )
        if name == "investigate_player":
            who = args.get("player", "<player>")
            return (
                f"Investigate {who}: dxrp_players_get_all with search, then "
                "dxrp_players_get, dxrp_sanctions_get_all with player_id_filter, and "
                "dxrp_players_get_players_with_alts. Summarise rank, playtime, "
                "sanctions and any alt accounts."
            )
        raise ToolError(f"Unknown prompt: {name}")


def _annotations(tool: dict) -> ToolAnnotations:
    is_read = tool["access"] == "read"
    return ToolAnnotations(
        readOnlyHint=is_read,
        destructiveHint=not is_read,
        openWorldHint=True,
    )


def _tool_source(index: int, tool: dict, schema: dict) -> tuple[str, str, dict[str, Any]]:
    """Build a function whose signature is the tool's input schema."""
    props = schema.get("properties") or {}
    required = set(schema.get("required") or [])
    params: list[str] = []
    optional: list[str] = []
    passed: list[str] = []
    for key, spec in props.items():
        if key in ("confirm", "dry_run"):
            continue
        py = _snake(key)
        if not py or py[0].isdigit():
            py = "p_" + py
        if keyword.iskeyword(py):
            py += "_"
        base = {
            "string": "str",
            "array": "list[Any]",
            "object": "dict[str, Any]",
            "boolean": "bool",
            "integer": "int",
            "number": "float",
        }.get(spec.get("type"), "Any")
        desc = spec.get("description") or key
        ann = f"Annotated[{base}, Field(description={desc!r})]"
        if key in required:
            params.append(f"{py}: {ann}")
        else:
            optional.append(f"{py}: {ann} | None = None")
        passed.append(f"{key!r}: {py}")
    params.extend(optional)
    if tool["access"] != "read":
        params.append("confirm: bool = False")
        params.append("dry_run: bool = False")
        passed.append("'confirm': confirm")
        passed.append("'dry_run': dry_run")
    fn = f"_tool_{index}"
    src = f"def {fn}({', '.join(params) or ''}) -> str:\n"
    src += f"    return _invoke({tool['name']!r}, {{{', '.join(passed)}}})\n"
    return fn, src, {
        "_invoke": None,
        "Annotated": Annotated,
        "Field": Field,
        "Any": Any,
    }


def build_server(runtime: Runtime) -> MCPServer:
    mcp = MCPServer(
        name="dxrp-mcp",
        version=VERSION,
        instructions=INSTRUCTIONS,
    )
    for index, tool in enumerate(runtime.visible):
        schema = runtime.catalog.input_schema(tool)
        fn_name, src, ns = _tool_source(index, tool, schema)
        ns["_invoke"] = runtime.invoke
        exec(src, ns)  # noqa: S102 - source is generated from the catalog, not input
        description = runtime.catalog.describe(tool)["description"]
        mcp.tool(
            name=tool["name"],
            description=description,
            annotations=_annotations(tool),
            structured_output=False,
        )(ns[fn_name])

    def make_reader(resource_uri: str):
        def read() -> str:
            return runtime.read_resource(resource_uri)

        return read

    for uri, name, mime in (
        ("dxrp://catalog", "Tool catalog", "application/json"),
        ("dxrp://openapi", "OpenAPI document", "application/yaml"),
        ("dxrp://players/online", "Players online", "application/json"),
        ("dxrp://servers", "Servers", "application/json"),
    ):
        mcp.resource(uri, name=name, mime_type=mime)(make_reader(uri))

    @mcp.prompt(name="who_is_online", description="Answer who is playing right now, with server context")
    def who_is_online() -> str:
        return runtime.prompt("who_is_online", {})

    @mcp.prompt(
        name="investigate_player",
        description="Profile, sanctions, notes and alts for one player",
    )
    def investigate_player(player: str) -> str:
        return runtime.prompt("investigate_player", {"player": player})

    return mcp


def serve(
    read_only: bool = True,
    include_session_only: bool = False,
    allow_unverified_scopes: bool = False,
    toolsets: set[str] | None = None,
    transport: str = "stdio",
    host: str = "127.0.0.1",
    port: int = 8765,
    path: str = "/mcp",
) -> int:
    try:
        runtime = Runtime(
            read_only=read_only,
            include_session_only=include_session_only,
            allow_unverified_scopes=allow_unverified_scopes,
            toolsets=toolsets,
        )
    except (RuntimeError, TypeError) as e:
        print(f"dxrp-mcp: {e}", file=sys.stderr)
        return 2

    print(
        f"dxrp-mcp {VERSION} ready: {len(runtime.visible)} tools"
        f"{' (read-only)' if read_only else ''}, scope gating "
        f"{'on' if runtime.granted is not None else 'off'}, transport {transport}",
        file=sys.stderr,
        flush=True,
    )

    mcp = build_server(runtime)
    if transport in ("http", "streamable-http"):
        mcp.run(
            transport="streamable-http",
            host=host,
            port=port,
            streamable_http_path=path,
        )
    else:
        mcp.run(transport="stdio")
    return 0


def doctor() -> int:
    """Print the identity, tenant, scope and catalog state the server would use."""
    try:
        runtime = Runtime(read_only=True)
    except (RuntimeError, TypeError) as e:
        print(f"dxrp-mcp doctor: {e}", file=sys.stderr)
        return 2
    me = runtime.me or {}
    roles = me.get("roles") or []
    tenant = str(roles[0]).split(":")[0] if roles else "unknown"
    masked = tenant[:8] + "…" if tenant and tenant != "unknown" else tenant
    print("dxrp-mcp doctor")
    print(f"  identity:      {'api key' if me.get('isApiKey') else 'session'}")
    print(f"  tenant:        {masked}")
    print(f"  scopes:        {len(runtime.granted or set())}")
    print(f"  catalog:       {len(runtime.catalog.all())} tools")
    print(f"  visible:       {len(runtime.visible)} (read-only)")
    print("  protocol:      2026-07-28, 2025-11-25, 2025-06-18, 2024-11-05")
    print("  transports:    stdio, streamable-http")
    try:
        ops.servers_get_all(runtime.client, page_size=1)
    except DxrpError as e:
        if e.status == 403:
            print(
                "  tenant check:  WARNING — identity/me answered 200 but a tenant-scoped "
                "read answered 403; x-tenant does not match the key"
            )
        else:
            print(f"  tenant check:  read failed: {e.status}")
    else:
        print("  tenant check:  ok")
    return 0
