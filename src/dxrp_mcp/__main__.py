"""`python -m dxrp_mcp` — stdio MCP server for the DXRP API.

    python -m dxrp_mcp                 # stdio, writes allowed behind confirm
    python -m dxrp_mcp --read-only     # only the 151 read tools
    python -m dxrp_mcp --list-tools    # print the catalog and exit
"""

from __future__ import annotations

import argparse
import json
import sys

from .server import VERSION, Server, serve


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="dxrp_mcp")
    ap.add_argument("--read-only", action="store_true", help="expose only GET tools")
    ap.add_argument("--include-session-only", action="store_true", help="also list operations that need a portal session cookie")
    ap.add_argument("--allow-unverified-scopes", action="store_true", help="also list writes whose scope the public table does not name")
    ap.add_argument("--list-tools", action="store_true", help="print the tool list as JSON and exit")
    ap.add_argument("--group", help="with --list-tools, filter to one group slug")
    args = ap.parse_args(argv)

    if args.list_tools:
        server = Server(offline=True, read_only=args.read_only)
        tools = [server.catalog.describe(t) for t in server.catalog.visible(
            None,
            read_only=args.read_only,
            include_session_only=args.include_session_only,
            allow_unverified_scopes=args.allow_unverified_scopes,
        )]
        if args.group:
            tools = [
                t
                for t in tools
                if any(
                    g["group_slug"] == args.group and t["name"] in {x["name"] for x in g["tools"]}
                    for g in server.catalog.tools_spec["groups"]
                )
            ]
        json.dump(
            {
                "version": VERSION,
                "count": len(tools),
                "read_only": args.read_only or server.read_only,
                "tools": tools,
            },
            sys.stdout,
            indent=2,
        )
        print()
        return 0

    return serve(
        read_only=args.read_only,
        include_session_only=args.include_session_only,
        allow_unverified_scopes=args.allow_unverified_scopes,
    )


if __name__ == "__main__":
    raise SystemExit(main())
