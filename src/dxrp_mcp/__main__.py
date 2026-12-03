"""`python -m dxrp_mcp` — the DXRP MCP server.

    python -m dxrp_mcp                      # stdio, read-only (default)
    python -m dxrp_mcp --allow-writes       # write tools, each still confirm-gated
    python -m dxrp_mcp --transport http     # Streamable HTTP on 127.0.0.1:8765/mcp
    python -m dxrp_mcp --list-tools         # catalog as JSON, no credentials
    python -m dxrp_mcp --doctor             # identity, tenant and scope diagnosis
"""

from __future__ import annotations

import argparse
import json
import sys

from .catalog import Catalog
from .server import VERSION, doctor, serve


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="dxrp_mcp")
    ap.add_argument("--read-only", action="store_true", help="expose only GET tools (the default)")
    ap.add_argument("--allow-writes", action="store_true", help="also expose write tools; each still needs confirm=true")
    ap.add_argument("--include-session-only", action="store_true", help="also list operations that need a portal session cookie")
    ap.add_argument("--allow-unverified-scopes", action="store_true", help="also list writes whose scope the public table does not name")
    ap.add_argument("--toolsets", help="comma-separated group slugs, e.g. players,servers")
    ap.add_argument("--transport", choices=["stdio", "http"], default="stdio")
    ap.add_argument("--host", default="127.0.0.1", help="HTTP bind host")
    ap.add_argument("--port", type=int, default=8765, help="HTTP bind port")
    ap.add_argument("--path", default="/mcp", help="HTTP path")
    ap.add_argument("--list-tools", action="store_true", help="print the tool list as JSON and exit")
    ap.add_argument("--group", help="with --list-tools, filter to one group slug")
    ap.add_argument("--doctor", action="store_true", help="print identity, tenant, scopes and catalog state")
    args = ap.parse_args(argv)

    if args.read_only and args.allow_writes:
        ap.error("choose --read-only or --allow-writes, not both")
    read_only = not args.allow_writes
    toolsets = (
        {s.strip() for s in args.toolsets.split(",") if s.strip()}
        if args.toolsets
        else None
    )

    if args.list_tools:
        catalog = Catalog()
        visible = catalog.visible(
            None,
            read_only=read_only,
            include_session_only=args.include_session_only,
            allow_unverified_scopes=args.allow_unverified_scopes,
        )
        if toolsets:
            visible = [t for t in visible if t["group_slug"] in toolsets]
        if args.group:
            visible = [t for t in visible if t["group_slug"] == args.group]
        tools = [catalog.describe(t) for t in visible]
        json.dump(
            {
                "version": VERSION,
                "count": len(tools),
                "read_only": read_only,
                "tools": tools,
            },
            sys.stdout,
            indent=2,
        )
        print()
        return 0

    if args.doctor:
        return doctor()

    return serve(
        read_only=read_only,
        include_session_only=args.include_session_only,
        allow_unverified_scopes=args.allow_unverified_scopes,
        toolsets=toolsets,
        transport=args.transport,
        host=args.host,
        port=args.port,
        path=args.path,
    )


if __name__ == "__main__":
    raise SystemExit(main())
