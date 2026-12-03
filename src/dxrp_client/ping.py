"""Smoke test for the generated client: `python -m dxrp_client.ping players`.

Prints real data from the live API — the T1 acceptance check. Nothing is
written: it only calls `<resource>_get_all` and shows what came back.
"""

from __future__ import annotations

import sys
from typing import Any

from ._http import Client, DxrpError
from . import operations as ops


def _pick(resource: str):
    """Find the list operation for a resource name, e.g. players -> players_get_all."""
    name = f"{resource}_get_all"
    fn = getattr(ops, name, None)
    if fn:
        return name, fn
    candidates = [n for n in dir(ops) if n.startswith(resource + "_") and not n.startswith("_")]
    if not candidates:
        raise SystemExit(f"no operation for {resource!r}; try one of: players, servers, ranks, factions, items")
    return candidates[0], getattr(ops, candidates[0])


def _summarise(payload: Any) -> str:
    if isinstance(payload, list):
        names = [str(x.get("name") or x.get("id")) for x in payload[:5] if isinstance(x, dict)]
        return f"list of {len(payload)}" + (f" — first: {', '.join(names)}" if names else "")
    if isinstance(payload, dict):
        items = payload.get("items")
        if isinstance(items, list):
            names = [str(x.get("name") or x.get("id")) for x in items[:5] if isinstance(x, dict)]
            total = payload.get("totalCount", len(items))
            return f"page of {len(items)} (total {total})" + (f" — first: {', '.join(names)}" if names else "")
        keys = ", ".join(list(payload)[:8])
        return f"object with keys: {keys}"
    return type(payload).__name__


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    resource = argv[0] if argv else "players"
    client = Client()
    name, fn = _pick(resource)
    try:
        payload = fn(client, page_size=5) if "page_size" in fn.__code__.co_varnames else fn(client)
    except DxrpError as e:
        print(f"FAIL {name}: {e}")
        if e.trace_id:
            print(f"traceId {e.trace_id}")
        return 1
    print(f"ok   {name}")
    print(f"     {_summarise(payload)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
