#!/usr/bin/env python3
"""Probe the live DXRP API and record response *shapes* (never values).

Reads spec/inventory.json, walks every GET operation, resolves path parameters
from real IDs discovered via the list endpoints, calls the API and records
status code plus a redacted shape tree.

Credentials come from the environment:
    DXRP_API_KEY   required   (profile .env, never committed)
    DXRP_TENANT    required   (x-tenant header)

Output: spec/probes.json

Usage:
    python tools/probe_api.py --inventory spec/inventory.json --out spec/probes.json
    python tools/probe_api.py --only players,servers --limit 20
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://api.dxrp.net"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36"
)
RATE_DELAY = 1.05  # API allows 10 requests / 10 s per key

# Defence in depth: the inventory is regenerated from a third-party bundle, so a
# hostile path must not be able to send the API key to another host.
SAFE_PATH = re.compile(r"^/v1/[A-Za-z0-9_{}/.\-]*(\?[A-Za-z0-9_{}&=.,%\-]*)?$")


def is_safe_path(path: str) -> bool:
    return bool(SAFE_PATH.match(path)) and ".." not in path and "//" not in path


# ---------------------------------------------------------------- http


def call(path: str, key: str, tenant: str) -> tuple[int, str, bytes]:
    if not is_safe_path(path):
        raise SystemExit(f"refusing to probe an unsafe path: {path!r}")
    req = urllib.request.Request(BASE + path, method="GET")
    req.add_header("X-Api-Key", key)
    req.add_header("x-tenant", tenant)
    req.add_header("Accept", "application/json")
    req.add_header("User-Agent", UA)
    req.add_header("Origin", "https://dxrp.net")
    req.add_header("Referer", "https://dxrp.net/")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.headers.get("content-type", ""), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("content-type", ""), e.read()
    except Exception as e:  # noqa: BLE001 - network/DNS/timeout
        return 0, "error", str(e).encode()


def shape(value, depth: int = 0) -> dict:
    """A redacted type tree: keys and types only, never values."""
    if depth > 5:
        return {"type": "…"}
    if value is None:
        return {"type": "null"}
    if isinstance(value, bool):
        return {"type": "boolean"}
    if isinstance(value, int):
        return {"type": "integer"}
    if isinstance(value, float):
        return {"type": "number"}
    if isinstance(value, str):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}T[\d:.]+.*", value):
            return {"type": "string", "format": "date-time"}
        if re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", value):
            return {"type": "string", "format": "uuid"}
        return {"type": "string"}
    if isinstance(value, list):
        return {"type": "array", "items": shape(value[0], depth + 1) if value else {}}
    if isinstance(value, dict):
        return {"type": "object", "properties": {k: shape(v, depth + 1) for k, v in value.items()}}
    return {"type": "unknown"}


# ---------------------------------------------------------------- ids


def harvest_ids(payload, into: dict[str, list[str]], depth: int = 0) -> None:
    """Collect id-shaped string fields so path params can be resolved."""
    if depth > 4 or payload is None:
        return
    if isinstance(payload, list):
        for item in payload[:10]:
            harvest_ids(item, into, depth + 1)
        return
    if not isinstance(payload, dict):
        return
    for k, v in payload.items():
        if isinstance(v, str) and (k == "id" or k.endswith("Id")) and len(v) <= 64:
            if k not in into:
                into[k] = []
            if v not in into[k] and len(into[k]) < 5:
                into[k].append(v)
        elif isinstance(v, (dict, list)):
            harvest_ids(v, into, depth + 1)


# parameter name -> id key candidates
PARAM_KEYS = {
    "steamId": ["steamId", "id"],
    "playerId": ["playerId", "id"],
    "id": ["id"],
    "serverId": ["serverId", "id"],
    "rankId": ["rankId", "id"],
    "mapId": ["mapId", "id"],
    "factionId": ["factionId", "id"],
    "itemId": ["itemId", "id"],
    "addonId": ["addonId", "id"],
    "revisionId": ["revisionId", "id"],
    "productId": ["productId", "id"],
    "rulesetId": ["rulesetId", "id"],
    "tenantId": ["tenantId", "id"],
    "backupId": ["backupId", "id"],
    "couponId": ["couponId", "id"],
    "notificationId": ["notificationId", "id"],
    "sanctionId": ["sanctionId", "id"],
    "inviteId": ["inviteId", "id"],
    "payoutRequestId": ["payoutRequestId", "id"],
    "entitlementId": ["entitlementId", "id"],
    "commentId": ["commentId", "id"],
    "userId": ["userId", "id"],
    "assetId": ["assetId", "id"],
    "gameId": ["gameId", "id"],
    "number": ["number"],
    "slug": ["slug"],
}


def resolve(param: str, scoped: dict[str, list[str]], global_ids: dict[str, list[str]]) -> str | None:
    """Resolve a path parameter, preferring ids harvested from the same tag.

    The harvest is per collection as well as global: every path parameter called
    `{id}` would otherwise be filled with the first id of whatever list happened
    to answer first, which probes the wrong entity's route.
    """
    candidates = PARAM_KEYS.get(param, [param, "id"])
    for source in (scoped, global_ids):
        for cand in candidates:
            if source.get(cand):
                return source[cand][0]
    return None


# ---------------------------------------------------------------- main


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", default="spec/inventory.json")
    ap.add_argument("--out", default="spec/probes.json")
    ap.add_argument("--only", default="", help="comma separated tags")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--delay", type=float, default=RATE_DELAY)
    args = ap.parse_args()

    key = os.environ.get("DXRP_API_KEY", "").strip()
    tenant = os.environ.get("DXRP_TENANT", "").strip()
    if not key or not tenant:
        print("DXRP_API_KEY and DXRP_TENANT must be set", file=sys.stderr)
        return 2

    inv = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
    ops = [o for o in inv["operations"] if o["verb"] == "GET"]
    if args.only:
        wanted = {t.strip() for t in args.only.split(",") if t.strip()}
        ops = [o for o in ops if o["tag"] in wanted]

    ids: dict[str, list[str]] = {}
    ids_by_tag: dict[str, dict[str, list[str]]] = {}

    # Pass 1: every parameterless list endpoint feeds the ID map, scoped to its tag.
    lists = [o for o in ops if not any(p["in"] == "path" for p in o["parameters"])]
    for op in lists:
        status, _ct, body = call(op["path"], key, tenant)
        if status == 200 and body:
            try:
                payload = json.loads(body)
            except json.JSONDecodeError:
                payload = None
            if payload is not None:
                harvest_ids(payload, ids)
                harvest_ids(payload, ids_by_tag.setdefault(op["tag"], {}))
        time.sleep(args.delay)
    print(f"discovered id keys: {sorted(ids)[:20]}{' …' if len(ids) > 20 else ''}")

    # Pass 2: probe everything, filling path parameters from the ID map.
    results = []
    probed = 0
    for op in ops:
        if args.limit and probed >= args.limit:
            break
        path = op["path"]
        unresolved = []
        for p in op["parameters"]:
            if p["in"] != "path":
                continue
            value = resolve(p["name"], ids_by_tag.get(op["tag"], {}), ids)
            if value is None:
                unresolved.append(p["name"])
            else:
                path = path.replace("{" + p["name"] + "}", urllib.parse.quote(value))
        entry = {
            "operation_id": op["operation_id"],
            "tag": op["tag"],
            "verb": op["verb"],
            "path": op["path"],
            "response_dto": op.get("response_dto"),
        }
        if unresolved:
            entry.update({"status": None, "skipped": "unresolved path params: " + ", ".join(unresolved)})
            results.append(entry)
            continue
        if op["parameters"] and any(p["in"] == "query" for p in op["parameters"]):
            # supply a sane page window for paged endpoints
            sep = "&" if "?" in path else "?"
            if "pageIndex" in {p["name"] for p in op["parameters"]}:
                path += f"{sep}pageIndex=0&pageSize=1"
        status, ctype, body = call(path, key, tenant)
        entry.update({"status": status, "content_type": ctype.split(";")[0]})
        if body and "json" in ctype:
            try:
                entry["shape"] = shape(json.loads(body))
            except json.JSONDecodeError:
                entry["shape"] = {"type": "unparseable-json"}
        elif body:
            entry["shape"] = {"type": "binary", "bytes": len(body)}
        results.append(entry)
        probed += 1
        if status == 429:
            wait = 10
            print("rate limited, sleeping 10s", file=sys.stderr)
            time.sleep(wait)
        else:
            time.sleep(args.delay)
        if probed % 20 == 0:
            print(f"  probed {probed}/{len(ops)}", file=sys.stderr)

    ok = sum(1 for r in results if r.get("status") == 200)
    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "base_url": BASE,
        "counts": {
            "operations": len(results),
            "probed": probed,
            "http_200": ok,
            "skipped": sum(1 for r in results if r.get("status") is None),
        },
        "results": sorted(results, key=lambda r: (r["path"], r["verb"])),
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"probed {probed} operations, {ok} answered 200 -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
