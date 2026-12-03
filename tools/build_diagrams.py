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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    catalog = load()
    outputs = {
        ASSETS / "endpoint-map.svg": endpoint_map(catalog),
        ASSETS / "endpoint-index.svg": endpoint_index(catalog),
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
