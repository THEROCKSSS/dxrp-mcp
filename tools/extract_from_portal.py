#!/usr/bin/env python3
"""Extract the DXRP HTTP API surface from the public portal bundle.

The DXRP portal (https://dxrp.net) is an Angular SPA that ships an NSwag-style
generated TypeScript client.  That client is a faithful, machine-readable
description of the server API: one wrapper method per operation, with

  * the HTTP verb              (this.http.request(`get`, ...))
  * the path template          (this.baseUrl + `/v1/players?`)
  * query parameter names      (g += `search=` + encodeURIComponent(...))
  * path parameter names       (n.replace(`{id}`, ...))
  * the response DTO           (process<Op> -> <Alias>.fromJS(...))
  * every DTO field            (class field list + init() assignments)

This tool pulls the live bundle, extracts all of that, and writes a single
inventory JSON.  It needs no credentials: the bundle is public.

Usage:
    python tools/extract_from_portal.py --out spec/inventory.json
    python tools/extract_from_portal.py --bundle-file path/to/main.js --out ...
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

PORTAL = "https://dxrp.net/"
UA = "Mozilla/5.0 (compatible; dxrp-mcp documentation extractor)"

# A path from a third-party bundle must never be able to redirect the request
# (or the API key) somewhere other than api.dxrp.net. Only relative /v1 paths
# are accepted: no scheme, no host, no traversal, no query or fragment.
SAFE_PATH = re.compile(r"^/v1/[A-Za-z0-9_{}/.\-]*$")


def is_safe_path(path: str) -> bool:
    return bool(SAFE_PATH.match(path)) and ".." not in path and "//" not in path


# ---------------------------------------------------------------- fetching


def http_get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def fetch_bundle() -> tuple[str, str]:
    """Return (bundle_url, bundle_source)."""
    html = http_get(PORTAL).decode("utf-8", "replace")
    names = re.findall(r'src="(main-[A-Z0-9]+\.js)"', html)
    if not names:
        raise SystemExit("could not find the main bundle in the portal index.html")
    name = names[0]
    url = PORTAL + name
    return url, http_get(url).decode("utf-8", "replace")


# ---------------------------------------------------------------- helpers


def balanced(src: str, start: int) -> int:
    """Index just past the brace-balanced block that starts at `start` (a '{')."""
    depth = 0
    i = start
    n = len(src)
    while i < n:
        c = src[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return n


# ---------------------------------------------------------------- operations

OP_START = re.compile(
    r"(?P<name>[A-Za-z_$][\w$]*)\((?P<sig>[^()]*)\)\{let\s+(?P<var>[A-Za-z_$][\w$]*)=this\.baseUrl\+`(?P<path>[^`]+)`"
)


def extract_operations(src: str) -> list[dict]:
    anchors = [(m.start(), m) for m in OP_START.finditer(src)]
    ops: list[dict] = []
    for idx, (pos, m) in enumerate(anchors):
        name = m.group("name")
        if name.startswith("process") or name in ("constructor", "init", "fromJS", "toJSON"):
            continue
        # Bound this wrapper: up to the next operation start, or 8 KB.
        end = anchors[idx + 1][0] if idx + 1 < len(anchors) else min(len(src), pos + 8000)
        window = src[m.end(): end]

        call = re.search(r"this\.http\.request\(`(get|post|put|delete|patch)`", window)
        if not call:
            continue
        body_window = window[: call.start()]

        path = m.group("path")
        if not is_safe_path(path.rstrip("?")):
            print(f"skipping unsafe path from bundle: {path!r}", file=sys.stderr)
            continue
        params: list[dict] = []

        for pm in re.finditer(r"replace\(`\{(\w+)\}`,encodeURIComponent\(``\+(\w+)\)\)", body_window):
            params.append({"in": "path", "name": pm.group(1)})

        for qm in re.finditer(r"\+=\s*`(\w+)=`\s*\+\s*encodeURIComponent\(``\+(\w+)\)", body_window):
            if not any(p["name"] == qm.group(1) and p["in"] == "query" for p in params):
                params.append({"in": "query", "name": qm.group(1)})

        # Repeated query params appended inside a forEach: rankIds=...
        for qm in re.finditer(r"forEach\([^)]*?\{[^}]*?\+=\s*`(\w+)=`", body_window):
            if not any(p["name"] == qm.group(1) for p in params):
                params.append({"in": "query", "name": qm.group(1), "array": True})

        body_arg = None
        bm = re.search(r"body:JSON\.stringify\((\w+)\)", body_window)
        if bm:
            body_arg = bm.group(1)
            params.append({"in": "body", "name": body_arg})

        # Response DTO: the process<Op> helper reads `<Alias>.fromJS(...)`.
        # NSwag capitalises the first letter: `addonsV1_GetAll` -> `processAddonsV1_GetAll`.
        resp_alias = None
        proc_name = "process" + name[0].upper() + name[1:]
        pm = re.search(re.escape(proc_name) + r"\([^)]*\)\{", src[pos: min(len(src), pos + 30000)])
        if pm:
            base = pos + pm.end() - 1
            proc_body = src[base: balanced(src, base)]
            fm = re.search(r"([A-Za-z_$][\w$]*)\.fromJS\(", proc_body)
            if fm:
                resp_alias = fm.group(1)

        tag = name.split("V1_")[0] if "V1_" in name else re.split(r"[_A-Z]", name)[0]
        ops.append(
            {
                "operation_id": name,
                "tag": tag,
                "verb": call.group(1).upper(),
                "path": path.rstrip("?"),
                "parameters": params,
                "has_body": body_arg is not None,
                "response_dto": resp_alias,
            }
        )

    seen = set()
    unique = []
    for op in ops:
        key = (op["verb"], op["path"], op["operation_id"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(op)
    unique.sort(key=lambda o: (o["path"], o["verb"]))
    return unique


# ---------------------------------------------------------------- DTOs

DTO_START = re.compile(r"var\s+(?P<alias>[A-Za-z_$][\w$]*)=class\s+\w+\{")


def infer_type(init_expr: str, tojson_expr: str) -> str:
    text = init_expr + " " + tojson_expr
    if "new Date(" in text or "toISOString()" in text:
        return "string(date-time)"
    if re.search(r"\.map\(", init_expr):
        return "array"
    if "fromJS(" in init_expr:
        return "object"
    return "unknown"


def extract_dtos(src: str) -> dict[str, dict]:
    dtos: dict[str, dict] = {}
    for m in DTO_START.finditer(src):
        alias = m.group("alias")
        brace = src.index("{", m.start() + len(m.group(0)) - 1)
        body = src[brace + 1: balanced(src, brace) - 1]

        head = body.split("constructor", 1)[0]
        declared = re.findall(r"([A-Za-z_$][\w$]*);", head)

        init = ""
        im = re.search(r"init\(\w+\)\{(.*?)\}static fromJS", body, re.DOTALL)
        if im:
            init = im.group(1)
        tj = ""
        tm = re.search(r"toJSON\(\w+\)\{(.*?)\}\s*$", body, re.DOTALL)
        if tm:
            tj = tm.group(1)

        names = list(declared)
        for fm in re.finditer(r"this\.(\w+)=e\.(\w+)", init):
            if fm.group(1) not in names:
                names.append(fm.group(1))

        fields: list[dict] = []
        for fname in names:
            s = init.find("this." + fname + "=")
            if s == -1:
                fields.append({"name": fname, "type": "unknown"})
                continue
            nxt = init.find("this.", s + 1)
            expr = init[s: nxt if nxt != -1 else len(init)]
            tjm = re.search(rf"e\.{fname}=(.*?)(?:,e\.|$)", tj)
            fields.append({"name": fname, "type": infer_type(expr, tjm.group(1) if tjm else "")})

        dtos[alias] = {"fields": fields}
    return dtos


# ---------------------------------------------------------------- main


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="spec/inventory.json")
    ap.add_argument("--bundle-file", default=None, help="use a local bundle instead of downloading")
    args = ap.parse_args()

    if args.bundle_file:
        src = Path(args.bundle_file).read_text(encoding="utf-8", errors="replace")
        bundle_url = "file://" + str(Path(args.bundle_file).resolve())
    else:
        bundle_url, src = fetch_bundle()

    ops = extract_operations(src)
    dtos = extract_dtos(src)

    tags: dict[str, int] = {}
    for op in ops:
        tags[op["tag"]] = tags.get(op["tag"], 0) + 1

    inventory = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": {"portal": PORTAL, "bundle": bundle_url},
        "counts": {"operations": len(ops), "dtos": len(dtos), "tags": len(tags)},
        "tags": dict(sorted(tags.items())),
        "operations": ops,
        "dtos": dtos,
    }

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")

    print(f"bundle: {bundle_url}")
    print(f"operations: {len(ops)}  dtos: {len(dtos)}  tags: {len(tags)}")
    print(f"with response DTO: {sum(1 for o in ops if o['response_dto'])}")
    print(f"with body:        {sum(1 for o in ops if o['has_body'])}")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
