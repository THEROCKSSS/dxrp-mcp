"""Smoke test for the generated client: `python -m dxrp_client.ping players`.

Prints real data from the live API — the T1 acceptance check. Nothing is
written: it only calls `<resource>_get_all` and shows what came back.
"""

from __future__ import annotations

import inspect
import json
import sys
from pathlib import Path
from typing import Any

from . import operations as ops
from ._http import Client, DxrpError

ROOT = Path(__file__).resolve().parent.parent.parent


def _read_functions() -> set[str]:
    """Function names whose operation is a read; the fallback never picks a write."""
    try:
        mapping = json.loads((ROOT / "spec" / "client_map.json").read_text(encoding="utf-8"))
        catalog_path = ROOT / "spec" / "tools.json"
        if catalog_path.exists():
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            return {
                mapping[t["operation_id"]]
                for g in catalog["groups"]
                for t in g["tools"]
                if t["access"] == "read"
            }
        inventory = json.loads((ROOT / "spec" / "inventory.json").read_text(encoding="utf-8"))
        return {
            mapping[o["operation_id"]]
            for o in inventory["operations"]
            if o["verb"] in ("GET", "HEAD", "OPTIONS")
        }
    except (OSError, ValueError, KeyError):
        return set()


def _pick(resource: str):
    """Find the list operation for a resource name, e.g. players -> players_get_all."""
    name = f"{resource}_get_all"
    fn = getattr(ops, name, None)
    if fn:
        return name, fn
    reads = _read_functions()
    candidates = [
        n
        for n in dir(ops)
        if n.startswith(resource + "_") and not n.startswith("_") and n in reads
    ]
    if not candidates:
        raise SystemExit(
            f"no read operation for {resource!r}; try one of: players, servers, ranks, factions, items"
        )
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
        payload = fn(client, page_size=5) if "page_size" in inspect.signature(fn).parameters else fn(client)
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
