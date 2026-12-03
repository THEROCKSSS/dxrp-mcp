#!/usr/bin/env python3
"""Render the DXRP API reference from spec/inventory.json (+ spec/probes.json).

Outputs
    spec/openapi.yaml                 OpenAPI 3.1 description of the whole API
    docs/api/endpoints/<tag>.md       one human-readable page per tag
    docs/api/endpoints/README.md      index of every tag

Every operation carries its provenance:
    x-dxrp-source = "portal-bundle"        discovered in the generated client
    x-dxrp-verified = true|false           a live probe answered it
    x-dxrp-observed-status = 200|403|...   what the probe actually got

Usage:
    python tools/build_docs.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
INV = ROOT / "spec" / "inventory.json"
PROBES = ROOT / "spec" / "probes.json"
OUT_SPEC = ROOT / "spec" / "openapi.yaml"
OUT_DOCS = ROOT / "docs" / "api" / "endpoints"

BASE_URL = "https://api.dxrp.net"

# Tags that are part of the public (unauthenticated) surface.
PUBLIC_PREFIX = "public"


# ---------------------------------------------------------------- naming


def humanize(word: str) -> str:
    """playersPlatform -> Players (Platform)."""
    parts = re.findall(r"[A-Z]+(?![a-z])|[A-Z][a-z0-9]+|[a-z0-9]+", word)
    if not parts:
        return word
    head = parts[0].capitalize()
    tail = " ".join(p.lower() for p in parts[1:])
    return f"{head} ({tail})" if tail else head


def op_summary(op: dict) -> str:
    """playersV1_GetAll -> 'Get all players'."""
    raw = op["operation_id"].split("V1_")[-1] if "V1_" in op["operation_id"] else op["operation_id"]
    spaced = re.sub(r"(?<!^)(?=[A-Z])", " ", raw).lower()
    text = spaced[:1].upper() + spaced[1:]
    # "Get all" / "Get" alone says nothing; name the resource.
    if text.split()[0] in ("Get", "List", "Create", "Delete", "Update", "Set") and len(text.split()) < 3:
        text = f"{text} {humanize(op['tag']).lower()}"
    return text


def schema_name_for(op: dict, used: dict[str, str]) -> str:
    """Stable, human-readable schema name for a minified DTO alias."""
    alias = op["response_dto"]
    if alias in used:
        return used[alias]
    tag = op["tag"][:1].upper() + op["tag"][1:]
    suffix = op["operation_id"].split("V1_")[-1]
    name = f"{tag}{suffix}Response"
    # Sanitise for OpenAPI component keys.
    name = re.sub(r"[^A-Za-z0-9_.-]", "", name)
    used[alias] = name
    return name


# ---------------------------------------------------------------- schemas


def field_schema(t: str) -> dict:
    if t.startswith("string(date-time)"):
        return {"type": "string", "format": "date-time"}
    if t == "array":
        return {"type": "array", "items": {}}
    if t == "object":
        return {"type": "object"}
    return {}


def flatten_shape(props: dict, prefix: str = "", depth: int = 0, limit: int = 60) -> list[tuple[str, str]]:
    """Flatten a probe shape into dotted rows: `items[].id`, `string(uuid)`."""
    rows: list[tuple[str, str]] = []
    for name, meta in props.items():
        if len(rows) >= limit:
            break
        t = meta.get("type", "?")
        if meta.get("format"):
            t = f"{t} ({meta['format']})"
        if t == "array" and isinstance(meta.get("items"), dict):
            inner = meta["items"]
            inner_type = inner.get("type") or "unknown"
            if inner_type == "object" and inner.get("properties") and depth < 1:
                rows.append((f"{prefix}{name}", "array<object>"))
                rows.extend(
                    flatten_shape(inner["properties"], f"{prefix}{name}[].", depth + 1, limit - len(rows))
                )
                continue
            t = f"array<{inner_type}>"
        elif t == "object" and meta.get("properties") and depth < 1:
            rows.append((f"{prefix}{name}", "object"))
            rows.extend(
                flatten_shape(meta["properties"], f"{prefix}{name}.", depth + 1, limit - len(rows))
            )
            continue
        rows.append((f"{prefix}{name}", t))
    return rows


def build_components(inv: dict) -> tuple[dict, dict[str, str]]:
    schemas: dict[str, dict] = {}
    used: dict[str, str] = {}
    for op in inv["operations"]:
        alias = op.get("response_dto")
        if not alias or alias not in inv["dtos"]:
            continue
        name = schema_name_for(op, used)
        if name in schemas:
            continue
        fields = inv["dtos"][alias]["fields"]
        props = {}
        for f in fields:
            s = field_schema(f["type"])
            props[f["name"]] = s or {"description": "type not recoverable from the client bundle"}
        schemas[name] = {
            "type": "object",
            "x-dxrp-dto-alias": alias,
            "properties": props,
        }
    return schemas, used


# ---------------------------------------------------------------- openapi


def build_openapi(inv: dict, probes: dict) -> dict:
    schemas, used = build_components(inv)
    probe_by_op = {p["operation_id"]: p for p in probes.get("results", [])}

    paths: dict[str, dict] = {}
    for op in inv["operations"]:
        path = op["path"]
        item = paths.setdefault(path, {})
        probe = probe_by_op.get(op["operation_id"], {})

        params = []
        for p in op["parameters"]:
            if p["in"] == "body":
                continue
            schema: dict = {"type": "string"}
            if p.get("array"):
                schema = {"type": "array", "items": {"type": "string"}}
            params.append(
                {
                    "name": p["name"],
                    "in": p["in"],
                    "required": p["in"] == "path",
                    "schema": schema,
                }
            )

        operation: dict = {
            "operationId": op["operation_id"],
            "tags": [op["tag"]],
            "summary": op_summary(op),
            "parameters": params,
            "responses": {
                "200": {"description": "Success"},
                "401": {"description": "Missing or invalid X-Api-Key / X-Tenant"},
                "403": {"description": "The key lacks the required scope"},
                "404": {"description": "Resource does not exist"},
                "429": {"description": "Rate limit hit — respect Retry-After"},
            },
            "x-dxrp-source": "portal-bundle",
            "x-dxrp-verified": bool(probe.get("status") == 200),
        }
        if probe.get("status"):
            operation["x-dxrp-observed-status"] = probe["status"]
        if probe.get("skipped"):
            operation["x-dxrp-unprobed"] = probe["skipped"]

        if op.get("has_body"):
            operation["requestBody"] = {
                "required": True,
                "content": {"application/json": {"schema": {"type": "object"}}},
            }

        alias = op.get("response_dto")
        if alias and alias in used:
            ref = {"$ref": f"#/components/schemas/{used[alias]}"}
            operation["responses"]["200"]["content"] = {"application/json": {"schema": ref}}

        item[op["verb"].lower()] = operation

    tags = [{"name": t, "description": f"{n} operations"} for t, n in sorted(inv["tags"].items())]

    return {
        "openapi": "3.1.0",
        "info": {
            "title": "DXRP Network API",
            "version": "1.0.0",
            "description": (
                "Machine-readable description of the DXRP network API, extracted from the "
                "portal's generated TypeScript client and verified operation by operation "
                "against the live API. Every operation records whether a live probe answered it."
            ),
        },
        "servers": [{"url": BASE_URL}],
        "security": [{"ApiKey": [], "Tenant": []}],
        "tags": tags,
        "paths": dict(sorted(paths.items())),
        "components": {
            "securitySchemes": {
                "ApiKey": {"type": "apiKey", "in": "header", "name": "X-Api-Key"},
                "Tenant": {"type": "apiKey", "in": "header", "name": "x-tenant"},
            },
            "schemas": dict(sorted(schemas.items())),
        },
    }


# ---------------------------------------------------------------- markdown


STATUS_NOTE = {
    200: "verified",
    401: "auth rejected",
    403: "scope denied",
    404: "not found for the probed id",
    400: "bad request for the probed id",
}


def render_tag_page(tag: str, ops: list[dict], probes: dict) -> str:
    probe_by_op = {p["operation_id"]: p for p in probes.get("results", [])}
    lines = [f"# {humanize(tag)}", ""]
    lines.append(f"`{tag}` — {len(ops)} operations.")
    lines.append("")
    lines.append(
        "**verified** = a live probe answered `200` with this tenant's key; **denied/error** = "
        "the route exists and answered with an error (the number is the status the probe got); "
        "**unprobed** = no id was available to call it. Field types come from live values, so "
        "`null` means the field was null in the sample — the DTO says it exists, not that it is "
        "always null."
    )
    lines.append("")
    for op in ops:
        probe = probe_by_op.get(op["operation_id"], {})
        status = probe.get("status")
        if probe.get("skipped"):
            flag = "unprobed"
        elif status == 200:
            flag = "verified"
        elif status in STATUS_NOTE:
            flag = f"{status} ({STATUS_NOTE[status]})"
        elif status:
            flag = str(status)
        else:
            flag = "unprobed"

        lines.append(f"## `{op['verb']} {op['path']}`")
        lines.append("")
        lines.append(f"*{op_summary(op)}* — operation `{op['operation_id']}` — {flag}")
        lines.append("")

        params = [p for p in op["parameters"] if p["in"] != "body"]
        if params:
            lines.append("| Parameter | In |")
            lines.append("|---|---|")
            for p in params:
                lines.append(f"| `{p['name']}` | {p['in']} |")
            lines.append("")
        if op.get("has_body"):
            lines.append("Request body: JSON object.")
            lines.append("")

        alias = op.get("response_dto")
        shape = probe.get("shape")
        if shape:
            props = shape.get("properties") or {}
            if shape.get("type") == "array" and isinstance(shape.get("items"), dict):
                props = shape["items"].get("properties") or {}
            rows = flatten_shape(props, limit=60)
            if rows:
                lines.append("| Field | Type |")
                lines.append("|---|---|")
                for name, t in rows:
                    lines.append(f"| `{name}` | {t} |")
                lines.append("")
        if alias:
            lines.append(f"Response DTO in the portal client: `{alias}`.")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    inv = json.loads(INV.read_text(encoding="utf-8"))
    probes = json.loads(PROBES.read_text(encoding="utf-8")) if PROBES.exists() else {"results": []}

    spec = build_openapi(inv, probes)
    OUT_SPEC.parent.mkdir(parents=True, exist_ok=True)
    OUT_SPEC.write_text(
        yaml.safe_dump(spec, sort_keys=False, allow_unicode=True, width=1000), encoding="utf-8"
    )

    OUT_DOCS.mkdir(parents=True, exist_ok=True)
    by_tag: dict[str, list[dict]] = {}
    for op in inv["operations"]:
        by_tag.setdefault(op["tag"], []).append(op)

    index = ["# Endpoint reference", "", f"{len(inv['operations'])} operations across {len(by_tag)} tags.", ""]
    index.append("| Tag | Operations | Page |")
    index.append("|---|---|---|")
    for tag in sorted(by_tag):
        ops = sorted(by_tag[tag], key=lambda o: (o["path"], o["verb"]))
        page = f"{tag}.md"
        (OUT_DOCS / page).write_text(render_tag_page(tag, ops, probes), encoding="utf-8")
        index.append(f"| `{tag}` | {len(ops)} | [{humanize(tag)}]({page}) |")
    (OUT_DOCS / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")

    verified = sum(1 for o in inv["operations"] if any(
        p["operation_id"] == o["operation_id"] and p.get("status") == 200
        for p in probes.get("results", [])
    ))
    print(f"wrote {OUT_SPEC}")
    print(f"wrote {len(by_tag)} tag pages under {OUT_DOCS}")
    print(f"operations: {len(inv['operations'])}  verified 200: {verified}")


if __name__ == "__main__":
    main()
