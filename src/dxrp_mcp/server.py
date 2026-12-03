"""A dependency-free MCP server for the DXRP API.

Speaks JSON-RPC 2.0 over stdio, newline-delimited (the MCP stdio transport),
and exposes one tool per API operation plus a few resources and prompts.

Why no SDK: the Hermes plugin runs this on a machine that may not have the
`mcp` package, and the protocol surface used here is small. `tools/list`,
`tools/call`, `resources/*`, `prompts/*` and `initialize` are implemented
directly and exercised by `tests/test_mcp_server.py`.
"""

from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path
from typing import Any

from dxrp_client import Client, DxrpError
from dxrp_client import operations as ops

from .catalog import Catalog

VERSION = "0.1.0"
PROTOCOL = "2024-11-05"
ROOT = Path(__file__).resolve().parent.parent.parent


class Server:
    def __init__(
        self,
        client: Client | None = None,
        read_only: bool = False,
        include_session_only: bool = False,
        allow_unverified_scopes: bool = False,
        offline: bool = False,
    ):
        self.catalog = Catalog()
        self.client = client
        if self.client is None and not offline:
            # A serving process must authenticate. Offline mode exists for
            # --list-tools, which answers the catalog without any credentials.
            self.client = Client()
        self.read_only = read_only
        self.granted = self._fetch_scopes() if self.client else None
        self.visible = self.catalog.visible(
            self.granted,
            read_only=read_only,
            include_session_only=include_session_only,
            allow_unverified_scopes=allow_unverified_scopes,
        )

    # -- identity -------------------------------------------------------

    def _fetch_scopes(self) -> set[str]:
        """Scopes this key can use. A live server never falls back to no gating."""
        me = ops.identity_get_me(self.client)  # type: ignore[arg-type]
        perms = (me or {}).get("tenantPermissions") or {}
        if not isinstance(perms, dict):
            raise TypeError(
                "GET /v1/identity/me did not report tenantPermissions; refusing to list "
                "tools without a scope set"
            )
        return set(perms)

    # -- jsonrpc --------------------------------------------------------

    def handle(self, msg: dict) -> dict | None:
        method = msg.get("method")
        mid = msg.get("id")
        params = msg.get("params") or {}

        if method == "initialize":
            return self._ok(
                mid,
                {
                    "protocolVersion": PROTOCOL,
                    "capabilities": {
                        "tools": {"listChanged": False},
                        "resources": {"listChanged": False},
                        "prompts": {"listChanged": False},
                    },
                    "serverInfo": {"name": "dxrp-mcp", "version": VERSION},
                    "instructions": (
                        "Tools map one-to-one onto DXRP API operations. Reads are safe; "
                        "every write needs confirm=true and accepts dry_run=true."
                    ),
                },
            )
        if method in ("notifications/initialized", "initialized"):
            return None
        if method == "ping":
            return self._ok(mid, {})
        if method == "tools/list":
            return self._ok(mid, {"tools": [self.catalog.describe(t) for t in self.visible]})
        if method == "tools/call":
            return self._call_tool(mid, params)
        if method == "resources/list":
            return self._ok(mid, {"resources": self._resources()})
        if method == "resources/read":
            return self._read_resource(mid, params)
        if method == "prompts/list":
            return self._ok(mid, {"prompts": self._prompts()})
        if method == "prompts/get":
            return self._get_prompt(mid, params)

        return self._err(mid, -32601, f"Method not found: {method}")

    # -- tools ----------------------------------------------------------

    def _call_tool(self, mid: Any, params: dict) -> dict:
        name = params.get("name")
        args = params.get("arguments") or {}
        tool = self.catalog.get(name)
        if not tool or tool not in self.visible:
            return self._ok(mid, self._text(f"No such tool: {name}", error=True))

        # The confirm gate is local and must answer before anything that can
        # fail for an environmental reason (missing credentials, network). A
        # write tool that refuses for the wrong reason teaches the caller the
        # wrong fix.
        is_write = tool["access"] != "read"
        confirm = args.pop("confirm", False) is True
        dry_run = args.pop("dry_run", False) is True
        if is_write and not (confirm or dry_run):
            return self._ok(
                mid,
                self._text(
                    f"{name} is a write. Re-send with confirm=true "
                    "(add dry_run=true to preview the request).",
                    error=True,
                ),
            )

        if self.client is None:
            return self._ok(
                mid,
                self._text(
                    "No credentials: set DXRP_API_KEY and DXRP_TENANT in the environment "
                    "(or the Hermes profile .env) and restart the server.",
                    error=True,
                ),
            )

        fn_name = self.catalog.client_map.get(tool["operation_id"])

        kwargs: dict[str, Any] = {}
        for p in self.catalog.params.get(tool["operation_id"], []):
            from .catalog import _snake

            key = _snake(p["name"])
            if key in args:
                kwargs[key] = args[key]
        try:
            payload = getattr(ops, fn_name)(
                self.client,
                confirm=confirm,
                dry_run=dry_run,
                **({"body": kwargs.pop("body")} if "body" in kwargs else {}),
                **kwargs,
            )
        except TypeError as e:
            return self._ok(mid, self._text(f"bad arguments for {name}: {e}", error=True))
        except DxrpError as e:
            extra = f"\ntraceId {e.trace_id}" if e.trace_id else ""
            return self._ok(mid, self._text(f"{e}{extra}", error=True))
        except PermissionError as e:
            return self._ok(mid, self._text(str(e), error=True))
        except Exception as e:  # noqa: BLE001 - surfaced to the model, not swallowed
            return self._ok(mid, self._text(f"{type(e).__name__}: {e}", error=True))

        return self._ok(mid, self._text(_render(payload)))

    # -- resources ------------------------------------------------------

    def _resources(self) -> list[dict]:
        return [
            {
                "uri": "dxrp://catalog",
                "name": "Tool catalog",
                "description": "Every DXRP tool, grouped, with scopes",
                "mimeType": "application/json",
            },
            {
                "uri": "dxrp://openapi",
                "name": "OpenAPI document",
                "description": "The full DXRP OpenAPI 3.1 contract (YAML)",
                "mimeType": "application/yaml",
            },
            {
                "uri": "dxrp://players/online",
                "name": "Players online",
                "description": "Live roster of online players",
                "mimeType": "application/json",
            },
            {
                "uri": "dxrp://servers",
                "name": "Servers",
                "description": "Live server list with player counts",
                "mimeType": "application/json",
            },
        ]

    def _read_resource(self, mid: Any, params: dict) -> dict:
        uri = params.get("uri", "")
        try:
            if uri == "dxrp://catalog":
                body = (ROOT / "spec" / "tools.json").read_text(encoding="utf-8")
                mime = "application/json"
            elif uri == "dxrp://openapi":
                body = (ROOT / "spec" / "openapi.yaml").read_text(encoding="utf-8")
                mime = "application/yaml"
            elif uri == "dxrp://players/online":
                body = json.dumps(
                    ops.players_get_all(self.client, online_only=True, page_size=50), indent=2
                )
                mime = "application/json"
            elif uri == "dxrp://servers":
                body = json.dumps(ops.servers_get_all(self.client), indent=2)
                mime = "application/json"
            else:
                return self._err(mid, -32602, f"Unknown resource: {uri}")
        except Exception as e:  # noqa: BLE001
            return self._err(mid, -32000, f"{type(e).__name__}: {e}")
        return self._ok(mid, {"contents": [{"uri": uri, "mimeType": mime, "text": body}]})

    # -- prompts --------------------------------------------------------

    def _prompts(self) -> list[dict]:
        return [
            {
                "name": "who_is_online",
                "description": "Answer who is playing right now, with server context",
                "arguments": [],
            },
            {
                "name": "investigate_player",
                "description": "Profile, sanctions, notes and alts for one player",
                "arguments": [{"name": "player", "description": "Steam id or name", "required": True}],
            },
        ]

    def _get_prompt(self, mid: Any, params: dict) -> dict:
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "who_is_online":
            text = (
                "Use dxrp_players_online (fall back to dxrp_players_get_all with online_only=true) "
                "and dxrp_servers_get_all. Report how many are online, per server, and name them."
            )
        elif name == "investigate_player":
            who = args.get("player", "<player>")
            text = (
                f"Investigate {who}: dxrp_players_get_all with search, then dxrp_players_get, "
                "dxrp_sanctions_get_all with player_id_filter, and dxrp_players_alt. "
                "Summarise rank, playtime, sanctions and any alt accounts."
            )
        else:
            return self._err(mid, -32602, f"Unknown prompt: {name}")
        return self._ok(
            mid,
            {
                "description": name,
                "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
            },
        )

    # -- helpers --------------------------------------------------------

    @staticmethod
    def _text(text: str, error: bool = False) -> dict:
        if len(text) > 60000:
            text = text[:60000] + "\n… truncated"
        out = {"content": [{"type": "text", "text": text}]}
        if error:
            out["isError"] = True
        return out

    @staticmethod
    def _ok(mid: Any, result: dict) -> dict:
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    @staticmethod
    def _err(mid: Any, code: int, message: str) -> dict:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}


def _render(payload: Any) -> str:
    if payload is None:
        return "null"
    return json.dumps(payload, indent=2, ensure_ascii=False)


def serve(
    read_only: bool = False,
    include_session_only: bool = False,
    allow_unverified_scopes: bool = False,
) -> int:
    """Read newline-delimited JSON-RPC from stdin, write responses to stdout."""
    try:
        server = Server(
            read_only=read_only,
            include_session_only=include_session_only,
            allow_unverified_scopes=allow_unverified_scopes,
        )
    except (RuntimeError, TypeError) as e:
        print(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32000, "message": str(e)}}))
        print(str(e), file=sys.stderr)
        return 2

    print(
        f"dxrp-mcp {VERSION} ready: {len(server.visible)} tools"
        f"{' (read-only)' if read_only else ''}, scope gating "
        f"{'on' if server.granted else 'off (API reports no permissions)'}",
        file=sys.stderr,
        flush=True,
    )

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            print(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}), flush=True)
            continue
        if not isinstance(msg, dict):
            print(
                json.dumps(
                    {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "invalid request"}}
                ),
                flush=True,
            )
            continue
        is_notification = "id" not in msg
        try:
            response = server.handle(msg)
        except Exception as e:  # noqa: BLE001
            traceback.print_exc(file=sys.stderr)
            response = None if is_notification else {
                "jsonrpc": "2.0",
                "id": msg.get("id"),
                "error": {"code": -32603, "message": f"{type(e).__name__}: {e}"},
            }
        if response is not None and not is_notification:
            print(json.dumps(response), flush=True)
    return 0
