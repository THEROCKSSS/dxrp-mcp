#!/usr/bin/env python3
"""Generate the endpoint diagrams from the tool catalog.

    assets/endpoint-map.svg     tile map: ten groups, sized by tool count
    assets/endpoint-index.svg   every one of the 333 tools, grouped, with verb + path

Both are deterministic: same spec/tools.json in, byte-identical SVG out.
`--check` exits 1 when either file is stale, so CI catches a catalog change that
was not drawn.

Usage:
    python tools/build_diagrams.py
    python tools/build_diagrams.py --check
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "spec" / "tools.json"
ASSETS = ROOT / "assets"

BG = "#0f1420"
INK = "#e6ebf5"
DIM = "#8b96ad"
FAINT = "#4a5568"
READ = "#3ddc84"
WRITE = "#ff8a1f"
COLORS = [
    "#ff8a1f",
    "#3ec7ff",
    "#b58cff",
    "#3ddc84",
    "#ff5c8a",
    "#ffb02e",
    "#ff6b5e",
    "#4dd0c4",
    "#9aa7ff",
    "#d7e36b",
]
MONO = "ui-monospace, SFMono-Regular, Menlo, monospace"
SANS = 'ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif'

W = 1200
M = 32


def load() -> dict:
    catalog = json.loads(TOOLS.read_text(encoding="utf-8"))
    tools = [t for g in catalog["groups"] for t in g["tools"]]
    if len(tools) != catalog["totals"]["tools"]:
        raise SystemExit(
            f"catalog totals say {catalog['totals']['tools']} but hold {len(tools)} tools"
        )
    names = [t["name"] for t in tools]
    if len(names) != len(set(names)):
        raise SystemExit("duplicate tool names in the catalog")
    return catalog


def head(height: int, title: str, desc: str) -> list[str]:
    return [
        (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" '
        f'role="img" aria-labelledby="t d">'),
        f'<title id="t">{escape(title)}</title>',
        f'<desc id="d">{escape(desc)}</desc>',
        "<defs>",
        ('<linearGradient id="shine" x1="0" x2="1">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".05"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'),
        "</defs>",
        "<style>",
        f'text {{ font-family: {SANS}; fill: {INK}; }}',
        f".mono {{ font-family: {MONO}; }}",
        f".muted {{ fill: {DIM}; }}",
        f".faint {{ fill: {FAINT}; }}",
        ".tile { animation: reveal .55s ease-out both; transform-box: fill-box; transform-origin: center; }",
        "@keyframes reveal { from { opacity: 0; transform: scale(.94); } to { opacity: 1; transform: scale(1); } }",
        ".sweep { animation: sweep 9s ease-in-out infinite; }",
        "@keyframes sweep { 0%,45% { transform: translateX(-420px); } 62%,100% { transform: translateX(1400px); } }",
        "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }",
        "</style>",
        f'<rect width="{W}" height="{height}" rx="20" fill="{BG}"/>',
    ]


def sample_tools(group: dict, limit: int) -> list[dict]:
    """Pick short names, but always show at least one read and one write."""
    ranked = sorted(group["tools"], key=lambda t: (len(t["name"]), t["name"]))
    picks: list[dict] = []
    for t in ranked:
        if t["access"] == "read":
            picks.append(t)
            break
    # Prefer a create/update over a DELETE for the sample write.
    for t in ranked:
        if t["access"] == "write" and t["verb"] != "DELETE":
            picks.append(t)
            break
    if len(picks) < 2:
        for t in ranked:
            if t["access"] == "write" and t not in picks:
                picks.append(t)
                break
    for t in ranked:
        if len(picks) >= limit:
            break
        if t in picks or t["verb"] == "DELETE":
            continue
        picks.append(t)
    for t in ranked:
        if len(picks) >= limit:
            break
        if t not in picks:
            picks.append(t)
    return picks[:limit]


def tile(
    group: dict,
    color: str,
    x: int,
    y: int,
    w: int,
    h: int,
    index: int,
    samples: int,
) -> list[str]:
    total = len(group["tools"])
    read = group["read"]
    pct = (read / total * 100) if total else 0
    delay = f"{0.12 * index:.2f}s"
    stats_y = y + max(62, h - 34 - samples * 14 - 6)
    out = [
        f'<g class="tile" style="animation-delay:{delay}">',
        (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{color}" fill-opacity=".12" '
        f'stroke="{color}" stroke-opacity=".7"/>'),
        f'<text x="{x + 14}" y="{y + 27}" font-size="17" font-weight="700">{escape(group["name"])}</text>',
        (f'<text x="{x + w - 14}" y="{y + 30}" text-anchor="end" font-size="28" font-weight="800" '
        f'style="fill:{color}">{total}</text>'),
        (f'<text x="{x + w - 14}" y="{y + 46}" text-anchor="end" font-size="10" class="mono muted">'
        f'{escape(group["slug"])}</text>'),
        (f'<text x="{x + 14}" y="{stats_y}" font-size="10.5" class="muted">'
        f'{read} read · {total - read} write</text>'),
    ]
    for i, tool in enumerate(sample_tools(group, samples)):
        ink = READ if tool["access"] == "read" else WRITE
        out.append(
            f'<text x="{x + 14}" y="{y + h - 18 - (samples - 1 - i) * 14}" font-size="10.5" '
            f'class="mono" style="fill:{ink}" opacity=".9">{escape(tool["name"])}</text>'
        )
    out.append(
        f'<rect x="{x + 14}" y="{y + h - 8}" width="{w - 28}" height="4" rx="2" fill="{FAINT}"/>'
    )
    out.append(
        f'<rect x="{x + 14}" y="{y + h - 8}" width="{(w - 28) * pct / 100:.1f}" height="4" rx="2" fill="{READ}"/>'
    )
    out.append("</g>")
    return out


def endpoint_map(catalog: dict) -> str:
    groups = catalog["groups"]
    total = catalog["totals"]["tools"]
    read = catalog["totals"]["read"]
    height = 800
    rows = [(112, 190, 2), (314, 150, 3), (476, 130, 3), (618, 110, 2)]
    out = head(
        height,
        f"{total} DXRP API operations as MCP tools",
        "Every DXRP API operation is one MCP tool. Ten groups, bigger tile for more tools: "
        + ", ".join(f'{g["name"]} {len(g["tools"])}' for g in groups)
        + f". {total} tools in all; {read} read and {total - read} write.",
    )
    out += [
        f'<text x="{M}" y="56" font-size="29" font-weight="800">The whole DXRP API, as agent tools</text>',
        (f'<text x="{M}" y="84" font-size="14" class="muted">Every operation becomes one MCP tool. '
        f"Bigger tile, more tools. Ten groups.</text>"),
        (f'<text x="{W - M}" y="62" text-anchor="end" font-size="46" font-weight="800" '
        f'style="fill:{WRITE}">{total}</text>'),
        (f'<text x="{W - M}" y="84" text-anchor="end" font-size="12.5" class="muted">'
        f"tools · {read} read · {total - read} write</text>"),
    ]

    idx = 0
    tile_index = 0
    usable = W - 2 * M
    for y, h, per_row in rows:
        row = groups[idx : idx + per_row]
        idx += per_row
        raw = [max(220, usable * len(g["tools"]) / sum(len(x["tools"]) for x in row)) for g in row]
        scale = usable / sum(raw)
        widths = [int(v * scale) for v in raw]
        widths[-1] += usable - sum(widths)
        x = M
        for g, w in zip(row, widths):
            color = COLORS[tile_index % len(COLORS)]
            out += tile(g, color, x, y, w - 12, h, tile_index, 3 if h >= 150 else 2)
            tile_index += 1
            x += w

    out += [
        (f'<text x="{M}" y="{height - 14}" font-size="11" class="faint mono">'
        f'generated from spec/tools.json · tools/build_diagrams.py</text>'),
        (f'<text x="{W - M}" y="{height - 14}" text-anchor="end" font-size="11" class="faint mono">'
        f'{total} tools · {catalog["totals"]["verified"]} verified live</text>'),
        f'<rect class="sweep" x="0" y="112" width="320" height="{height - 140}" fill="url(#shine)"/>',
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def endpoint_index(catalog: dict) -> str:
    groups = catalog["groups"]
    row_h = 18
    head_h = 104
    heights = []
    for g in groups:
        heights.append(34 + len(g["tools"]) * row_h + 14)
    height = head_h + sum(heights) + 40
    out = head(
        height,
        f"All {catalog['totals']['tools']} DXRP API operations as MCP tools",
        "A grouped index of every operation: MCP tool name, HTTP verb, path, scope and probe state.",
    )
    out += [
        f'<text x="{M}" y="56" font-size="29" font-weight="800">Every DXRP tool, in one place</text>',
        (f'<text x="{M}" y="84" font-size="14" class="muted">'
        f'{catalog["totals"]["tools"]} operations · {catalog["totals"]["read"]} read · '
        f'{catalog["totals"]["write"]} write · {catalog["totals"]["verified"]} verified live</text>'),
    ]
    y = head_h
    for gi, g in enumerate(groups):
        color = COLORS[gi % len(COLORS)]
        out += [
            (f'<text x="{M}" y="{y}" font-size="16" font-weight="700" style="fill:{color}">'
            f'{escape(g["name"])}</text>'),
            (f'<text x="{W - M}" y="{y}" text-anchor="end" font-size="11" class="mono muted">'
            f'{escape(g["slug"])} · {len(g["tools"])} tools</text>'),
            f'<line x1="{M}" y1="{y + 8}" x2="{W - M}" y2="{y + 8}" stroke="{FAINT}" stroke-width="1"/>',
        ]
        y += 22
        for t in g["tools"]:
            access_color = READ if t["access"] == "read" else WRITE
            scope = t["scope"] if t["scope"] is not None else "scope unknown"
            out.append(
                f'<text x="{M}" y="{y}" font-size="10.5" class="mono" fill="{INK}">'
                f'{escape(t["name"])}</text>'
                f'<text x="{M + 360}" y="{y}" font-size="10" class="mono" fill="{access_color}">'
                f'{t["verb"]}</text>'
                f'<text x="{M + 420}" y="{y}" font-size="10" class="mono" fill="{DIM}">'
                f'{escape(t["path"])}</text>'
                f'<text x="{W - M}" y="{y}" text-anchor="end" font-size="9.5" class="mono" fill="{FAINT}">'
                f'{escape(scope)}</text>'
            )
            y += row_h
        y += 14
    out += [
        (f'<text x="{M}" y="{height - 16}" font-size="11" class="faint mono">'
        f'generated from spec/tools.json · one row per operation</text>'),
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def architecture(catalog: dict) -> str:
    """Layered architecture: client -> transport -> server gates -> typed client -> API."""
    height = 700
    out = head(
        height,
        "dxrp-mcp architecture",
        "MCP client to DXRP API: transports, scope and confirm gates, typed client, rate limit.",
    )
    out += [
        f'<text x="{M}" y="56" font-size="29" font-weight="800">One server, two transports, four gates</text>',
        (f'<text x="{M}" y="84" font-size="14" class="muted">'
        f'Every call crosses the same scope, confirm, rate-limit and tenant checks.</text>'),
    ]

    def box(x, y, w, h, title, lines, color):
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{color}" '
            f'fill-opacity=".10" stroke="{color}" stroke-opacity=".7"/>'
        )
        out.append(
            f'<text x="{x + 14}" y="{y + 26}" font-size="16" font-weight="700" '
            f'style="fill:{color}">{escape(title)}</text>'
        )
        for i, line in enumerate(lines):
            out.append(
                f'<text x="{x + 14}" y="{y + 50 + i * 17}" font-size="10.5" class="mono muted">'
                f"{escape(line)}</text>"
            )

    def arrow(x1, y1, x2, y2):
        out.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2 - 7}" y2="{y2}" stroke="{FAINT}" stroke-width="2"/>'
        )
        out.append(
            f'<polygon points="{x2},{y2} {x2 - 9},{y2 - 5} {x2 - 9},{y2 + 5}" fill="{FAINT}"/>'
        )

    box(32, 120, 210, 150, "MCP client", ["Claude / Codex / Hermes", "stdio or HTTP", "one tool per op"], "#3ec7ff")
    box(292, 120, 220, 150, "Transport", ["stdio (default)", "Streamable HTTP", "127.0.0.1:8765/mcp"], "#b58cff")
    box(562, 120, 290, 150, "MCP server", ["tool router + catalog", "scope gate (key perms)", "confirm / dry_run gate"], READ)
    box(902, 120, 266, 150, "DXRP API", ["https://api.dxrp.net/v1", "X-Api-Key + x-tenant", "problem+json + traceId"], WRITE)
    arrow(242, 195, 292, 195)
    arrow(512, 195, 562, 195)
    arrow(852, 195, 902, 195)

    stages = [
        ("tools/call", "name + arguments", "#3ec7ff"),
        ("scope gate", "visible() + key perms", READ),
        ("confirm gate", "write? confirm/dry_run", WRITE),
        ("rate limit", "10 req / 10 s per key", "#ffb02e"),
        ("HTTP", "HTTPS only, no redirect", "#b58cff"),
        ("result", "JSON or typed ToolError", "#4dd0c4"),
    ]
    x = 32
    for i, (title, sub, color) in enumerate(stages):
        box(x, 350, 170, 92, title, [sub], color)
        if i < len(stages) - 1:
            arrow(x + 170, 396, x + 200, 396)
        x += 200

    notes = [
        ("Fail closed", "no key -> exit 2; no perms -> no tools"),
        ("Read-only default", "--allow-writes hides writes until asked"),
        ("Session-only hidden", "39 ops need a portal cookie"),
        ("Package data", "wheel ships spec/, no checkout needed"),
    ]
    nw = (W - 2 * M - 3 * 16) / 4
    nx = M
    for title, sub in notes:
        out.append(
            f'<rect x="{nx:.0f}" y="500" width="{nw:.0f}" height="86" rx="10" fill="{BG}" '
            f'stroke="{FAINT}"/>'
        )
        out.append(
            f'<text x="{nx + 14:.0f}" y="528" font-size="12.5" font-weight="700">{escape(title)}</text>'
        )
        out.append(
            f'<text x="{nx + 14:.0f}" y="550" font-size="10" class="mono muted">{escape(sub)}</text>'
        )
        nx += nw + 16

    out += [
        (
            f'<text x="{M}" y="{height - 16}" font-size="11" class="faint mono">'
            f"generated from spec/tools.json · tools/build_diagrams.py</text>"
        ),
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def tool_lifecycle(catalog: dict) -> str:
    """One call, step by step, with the read/write split."""
    height = 520
    out = head(
        height,
        "Tool call lifecycle",
        "From tools/call to a typed result: scope gate, write gate, token bucket, HTTPS, problem+json.",
    )
    out += [
        f'<text x="{M}" y="56" font-size="29" font-weight="800">What happens to one tool call</text>',
        f'<text x="{M}" y="84" font-size="14" class="muted">Reads skip the confirm gate; writes cannot.</text>',
        f'<text x="{M}" y="140" font-size="12" class="mono" style="fill:{READ}">READ PATH</text>',
        f'<text x="{M}" y="300" font-size="12" class="mono" style="fill:{WRITE}">WRITE PATH</text>',
    ]

    def pill(x, y, w, h, text, color, sub=""):
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" fill="{color}" '
            f'fill-opacity=".12" stroke="{color}" stroke-opacity=".8"/>'
        )
        out.append(
            f'<text x="{x + w / 2}" y="{y + (22 if sub else 28)}" text-anchor="middle" '
            f'font-size="11.5" font-weight="700" style="fill:{color}">{escape(text)}</text>'
        )
        if sub:
            out.append(
                f'<text x="{x + w / 2}" y="{y + 38}" text-anchor="middle" font-size="9" '
                f'class="mono muted">{escape(sub)}</text>'
            )

    def arrow(x1, y, x2, color=FAINT):
        out.append(f'<line x1="{x1}" y1="{y}" x2="{x2 - 7}" y2="{y}" stroke="{color}" stroke-width="2"/>')
        out.append(f'<polygon points="{x2},{y} {x2 - 9},{y - 5} {x2 - 9},{y + 5}" fill="{color}"/>')

    steps = [
        ("tools/call", "name, args", "#3ec7ff"),
        ("catalog + scope", "visible + key perms", READ),
        ("token bucket", "10 req / 10 s", "#ffb02e"),
        ("HTTPS", "UA + Origin", "#b58cff"),
        ("API /v1", "GET / HEAD", READ),
        ("MCP result", "JSON text", "#4dd0c4"),
    ]
    x = M
    for i, (title, sub, color) in enumerate(steps):
        pill(x, 170, 166, 56, title, color, sub)
        if i < len(steps) - 1:
            arrow(x + 166, 198, x + 192)
        x += 192

    writes = [
        ("tools/call", "write tool present", "#3ec7ff"),
        ("scope gate", "write scope held", READ),
        ("confirm", "confirm or dry_run", WRITE),
        ("rate limit", "shares the bucket", "#ffb02e"),
        ("API /v1", "POST / PUT / PATCH / DELETE", WRITE),
        ("MCP result", "traceId on error", "#4dd0c4"),
    ]
    x = M
    for i, (title, sub, color) in enumerate(writes):
        pill(x, 330, 166, 56, title, color, sub)
        if i < len(writes) - 1:
            arrow(x + 166, 358, x + 192)
        x += 192

    out += [
        f'<rect x="{M}" y="420" width="{W - 2 * M}" height="54" rx="10" fill="{BG}" stroke="{FAINT}"/>',
        (f'<text x="{M + 16}" y="443" font-size="11.5" class="mono" style="fill:{DIM}">'
        f"no key -> exit 2 · no tenantPermissions -> no tools · write without confirm -> ToolError · "
        f"dry_run -> request preview</text>"),
        (f'<text x="{M + 16}" y="462" font-size="10.5" class="mono" style="fill:{FAINT}">'
        f"retry only idempotent GET on 429 · redirects refused · API key never leaves api.dxrp.net</text>"),
        f'<text x="{M}" y="{height - 16}" font-size="11" class="faint mono">generated · tools/build_diagrams.py</text>',
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def protocol_matrix(catalog: dict) -> str:
    """Revisions x features table."""
    height = 470
    revisions = ["2026-07-28", "2025-11-25", "2025-06-18", "2024-11-05"]
    features = [
        ("server/discover", ["yes", "no", "no", "no"]),
        ("initialize handshake", ["no", "yes", "yes", "yes"]),
        ("stateless requests", ["yes", "no", "no", "no"]),
        ("tools/list + tools/call", ["yes", "yes", "yes", "yes"]),
        ("resources + prompts", ["yes", "yes", "yes", "yes"]),
        ("logging capability", ["removed", "yes", "yes", "yes"]),
        ("serverInfo.version", ["yes", "yes", "yes", "yes"]),
    ]
    out = head(
        height,
        "Protocol revision matrix",
        "dxrp-mcp answers 2026-07-28 and the older initialize handshake revisions.",
    )
    out += [
        f'<text x="{M}" y="56" font-size="29" font-weight="800">Protocol matrix</text>',
        f'<text x="{M}" y="84" font-size="14" class="muted">One server, capability-detected per request.</text>',
    ]
    col_x = [430, 610, 790, 970]
    for i, rev in enumerate(revisions):
        out.append(
            f'<text x="{col_x[i]}" y="130" font-size="11" class="mono" style="fill:{INK}">{rev}</text>'
        )
    for r, (feature, values) in enumerate(features):
        y = 160 + r * 36
        out.append(
            f'<text x="{M}" y="{y}" font-size="11" class="mono" style="fill:{DIM}">{escape(feature)}</text>'
        )
        out.append(f'<line x1="{M}" y1="{y + 12}" x2="{W - M}" y2="{y + 12}" stroke="{FAINT}" stroke-width=".6"/>')
        for i, value in enumerate(values):
            color = READ if value == "yes" else (WRITE if value == "removed" else FAINT)
            out.append(
                f'<text x="{col_x[i]}" y="{y}" font-size="11" class="mono" style="fill:{color}">{value}</text>'
            )
    out += [
        (f'<text x="{M}" y="{height - 44}" font-size="11" class="mono" style="fill:{DIM}">'
        f"verified with the official SDK client: initialize -> 2025-11-25, discover() -> 2026-07-28</text>"),
        f'<text x="{M}" y="{height - 18}" font-size="11" class="faint mono">generated · tools/build_diagrams.py</text>',
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    catalog = load()
    outputs = {
        ASSETS / "endpoint-map.svg": endpoint_map(catalog),
        ASSETS / "endpoint-index.svg": endpoint_index(catalog),
        ASSETS / "architecture.svg": architecture(catalog),
        ASSETS / "tool-lifecycle.svg": tool_lifecycle(catalog),
        ASSETS / "protocol-matrix.svg": protocol_matrix(catalog),
    }
    if args.check:
        stale = [str(p.relative_to(ROOT)) for p, text in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        if stale:
            print("stale diagrams: " + ", ".join(stale))
            return 1
        print("diagrams are up to date")
        return 0
    ASSETS.mkdir(parents=True, exist_ok=True)
    for path, text in outputs.items():
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
