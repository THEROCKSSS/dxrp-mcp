#!/usr/bin/env python3
"""Generate the repo's SVG artwork from the catalog — deterministic, no network.

    assets/banner.svg   the header card: what this is, and the numbers
    assets/tools.svg    the tool treemap, one proportional tile per group

Same conventions as the profile repo's generated SVGs: dark ground, rounded tiles,
monospace labels, and byte-identical output for the same input so a diff means
the *data* changed.

Usage:
    python tools/build_svgs.py
    python tools/build_svgs.py --check     # exit 1 when the committed SVGs are stale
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

BG = "#0d1117"
INK = "#e6edf3"
DIM = "#8b949e"
FAINT = "#30363d"
ACCENT = "#58a6ff"

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
TILE_INSET = 3


def head(width: int, height: int, title: str) -> list[str]:
    return [
        (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'),
        ("<defs><pattern id=\"dots\" width=\"26\" height=\"26\" patternUnits=\"userSpaceOnUse\">"
        f'<circle cx="2" cy="2" r="1.1" fill="#161b22"/></pattern>'
        f'<style>.mono {{ font-family: {MONO}; }}'
        f'.ttl {{ font-size: 15px; font-weight: 700; fill: {ACCENT}; letter-spacing: 2.4px; }}'
        f'.h1 {{ font-size: 46px; font-weight: 700; fill: {INK}; letter-spacing: -0.5px; }}'
        f'.sub {{ font-size: 15px; fill: {DIM}; }}'
        f'.num {{ font-size: 34px; font-weight: 700; fill: {INK}; }}'
        f'.lbl {{ font-size: 12.5px; fill: {DIM}; letter-spacing: 0.3px; }}'
        f'.row {{ font-size: 14px; fill: {INK}; }}'
        f'.cnt {{ font-size: 14px; font-weight: 700; fill: {ACCENT}; }}'
        "</style></defs>"),
        f'<rect width="{width}" height="{height}" fill="{BG}"/>',
        f'<rect width="{width}" height="{height}" fill="url(#dots)" opacity="0.55"/>',
        f'<line x1="0" y1="4" x2="{width}" y2="4" stroke="{ACCENT}" stroke-width="3" opacity="0.85"/>',
    ]


def banner(catalog: dict) -> str:
    t = catalog["totals"]
    w, h = 1200, 320
    out = head(w, h, "DXRP MCP — one tool per API operation")
    out += [
        '<circle cx="1085" cy="92" r="120" fill="none" stroke="#203856" stroke-width="2"/>',
        '<circle cx="1085" cy="92" r="86" fill="none" stroke="#1f6feb" stroke-dasharray="3 9"/>',
        '<text class="mono ttl" x="64" y="66">DXRP · MCP SERVER</text>',
        '<text class="mono h1" x="62" y="124">Every API operation, one tool.</text>',
        ('<text class="mono sub" x="64" y="158">Generated from the portal\'s own client bundle — '
        'no endpoint is hand-written.</text>'),
    ]
    stats = [
        (t["tools"], "tools"),
        (t["groups"], "groups"),
        (t["read"], "read"),
        (t["write"], "write"),
        (t["verified"], "verified live"),
    ]
    x = 64
    for value, label in stats:
        out.append(f'<text class="mono num" x="{x}" y="238">{value}</text>')
        out.append(f'<text class="mono lbl" x="{x}" y="262">{escape(label).upper()}</text>')
        x += 210
    out += [
        f'<line x1="64" y1="284" x2="{w - 64}" y2="284" stroke="{FAINT}" stroke-width="1"/>',
        ('<text class="mono lbl" x="64" y="304">api.dxrp.net/v1 · X-Api-Key + x-tenant · '
        '10 req / 10 s · writes behind confirm</text>'),
    ]
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _row_layout(
    groups: list[dict],
    x: float,
    y: float,
    w: float,
    h: float,
) -> dict[str, tuple[float, float, float, float]]:
    """Lay groups into the reference's 3 / 3 / 4 tile rows, width by tool count."""
    if len(groups) != 10:
        raise ValueError(f"treemap layout expects 10 groups, found {len(groups)}")
    gap = 6.0
    available_h = h - gap * 2
    total_tools = sum(len(group["tools"]) for group in groups)
    rects: dict[str, tuple[float, float, float, float]] = {}
    cursor_y = y
    for row in (groups[0:3], groups[3:6], groups[6:]):
        if not row:
            continue
        row_h = available_h * sum(len(group["tools"]) for group in row) / total_tools
        available = w - gap * (len(row) - 1)
        total = sum(len(group["tools"]) for group in row)
        cursor_x = x
        for group in row:
            row_w = available * len(group["tools"]) / total
            rects[group["slug"]] = (cursor_x, cursor_y, row_w, row_h)
            cursor_x += row_w + gap
        cursor_y += row_h + gap
    return rects


def tools_chart(catalog: dict) -> str:
    groups = sorted(catalog["groups"], key=lambda group: len(group["tools"]), reverse=True)
    totals = catalog["totals"]
    width, height = 960, 480
    content_x, content_y, content_w, content_h = 30, 112, 900, 356
    rects = _row_layout(
        groups,
        content_x,
        content_y,
        content_w,
        content_h,
    )
    colors = {
        "platform": "#ff8a1f",
        "addons": "#b58cff",
        "economy": "#3ddc84",
        "public": "#ffb02e",
        "servers": "#3ec7ff",
        "world": "#ff5c8a",
        "moderation": "#ff6b6b",
        "items": "#7ee787",
        "factions": "#d2a8ff",
        "players": "#79c0ff",
    }
    labels = {
        "platform": "Platform & audit",
        "addons": "Addons & media",
        "economy": "Economy",
        "public": "Public surface",
        "servers": "Servers",
        "world": "World content",
        "moderation": "Moderation",
        "items": "Items",
        "factions": "Factions",
        "players": "Players",
    }
    slugs = {group["slug"] for group in groups}
    if set(colors) != slugs or set(labels) != slugs:
        raise ValueError("every group needs a color and a label")
    description = (
        "A tile map of the DXRP network API as agent tools: "
        + ", ".join(
            f"{labels[group['slug']]} {len(group['tools'])}" for group in groups
        )
        + f". {totals['tools']} operations: {totals['read']} read, {totals['write']} write, "
        f"{totals['verified']} verified live."
    )
    out = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-labelledby="dxrp-tools-title dxrp-tools-desc">'
        ),
        f'<title id="dxrp-tools-title">{totals["tools"]} tools in {len(groups)} toolsets across the DXRP API</title>',
        f'<desc id="dxrp-tools-desc">{escape(description)}</desc>',
        "<defs><style>",
        (
            'text { font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; '
            'fill: #e6ebf5; }'
        ),
        '.mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }',
        ".muted { fill: #8b96ad; }",
        (
            ".tile { opacity: 1; }"
        ),
        (
            "@media (prefers-reduced-motion: no-preference) { "
            ".tile { animation: rise .55s ease both; transform-box: fill-box; "
            "transform-origin: center; } }"
        ),
        "@keyframes rise { from { transform: translateY(6px); } to { transform: translateY(0); } }",
        "@media (prefers-reduced-motion: reduce) { .tile { opacity: 1; animation: none; } }",
        "</style></defs>",
        f'<rect width="{width}" height="{height}" rx="20" fill="#0f1420"/>',
        '<text x="30" y="56" font-size="28" font-weight="800">The whole DXRP API</text>',
        (
            '<text x="30" y="84" font-size="15" class="muted">'
            "Each area is a toolset. Bigger tile, more tools. Every operation is an agent tool.</text>"
        ),
        (
            f'<text x="{width - 30}" y="62" text-anchor="end" font-size="44" font-weight="800" '
            f'style="fill:#ff8a1f">{totals["tools"]}</text>'
        ),
        (
            f'<text x="{width - 30}" y="84" text-anchor="end" font-size="13" class="muted">'
            f"tools · {len(groups)} toolsets</text>"
        ),
        (
            f'<text x="30" y="103" font-size="10.5" class="mono muted">'
            f"{totals['read']} read · {totals['write']} write · {totals['verified']} verified live"
            "</text>"
        ),
    ]
    for index, group in enumerate(groups):
        rect = rects[group["slug"]]
        rx, ry, rw, rh = rect
        x, y, w, h = rx + TILE_INSET, ry + TILE_INSET, rw - 2 * TILE_INSET, rh - 2 * TILE_INSET
        if w < 36 or h < 30:
            raise ValueError(f"tile too small for {group['slug']}: {w:.1f}x{h:.1f}")
        slug = group["slug"]
        color = colors[slug]
        label = labels[slug]
        count = len(group["tools"])
        small = w < 160 or h < 80
        label_size = 12.5 if small else 15
        count_size = 17 if small else 22
        out.append(f'<g class="tile" style="animation-delay:{index * 35}ms">')
        out.append(f"<title>{escape(label)} — {count} tools</title>")
        out.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" '
            f'fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".70"/>'
        )
        out.append(
            f'<text x="{x + 13:.1f}" y="{y + 25:.1f}" font-size="{label_size}" '
            f'font-weight="700">{escape(label)}</text>'
        )
        out.append(
            f'<text x="{x + w - 13:.1f}" y="{y + 26:.1f}" text-anchor="end" '
            f'font-size="{count_size}" font-weight="800" style="fill:{color}">{count}</text>'
        )
        if w > 130 and h > 64:
            out.append(
                f'<text x="{x + w - 13:.1f}" y="{y + 41:.1f}" text-anchor="end" '
                f'font-size="9" class="mono muted">{escape(slug)}</text>'
            )
        if h > 78:
            out.append(
                f'<text x="{x + 13:.1f}" y="{y + 53:.1f}" font-size="9.5" class="mono muted">'
                f'{group["read"]}r · {group["write"]}w</text>'
            )
        names = [tool["name"].removeprefix("dxrp_") for tool in group["tools"]]
        max_chars = max(8, int((w - 26) / 6.0))
        fits = [name for name in names if len(name) <= max_chars]
        shown = fits[:2] if h >= 110 and w >= 150 else fits[:1]
        if not shown:
            shown = names[:1]
        if h >= 56 and w >= 110:
            for line, name in enumerate(shown):
                text = name if len(name) <= max_chars else name[: max_chars - 1] + "…"
                y_text = y + h - 12 - (len(shown) - 1 - line) * 14
                out.append(
                    f'<text x="{x + 13:.1f}" y="{y_text:.1f}" '
                    f'font-size="9.5" class="mono" style="fill:{color}" opacity=".85">{escape(text)}</text>'
                )
        out.append("</g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    catalog = json.loads(TOOLS.read_text(encoding="utf-8"))
    outputs = {
        ASSETS / "banner.svg": banner(catalog),
        ASSETS / "tools.svg": tools_chart(catalog),
    }

    if args.check:
        stale = [str(p.relative_to(ROOT)) for p, body in outputs.items()
                 if not p.exists() or p.read_text(encoding="utf-8") != body]
        if stale:
            print("stale svg: " + ", ".join(stale))
            return 1
        print("svgs up to date")
        return 0

    ASSETS.mkdir(parents=True, exist_ok=True)
    for path, body in outputs.items():
        path.write_text(body, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)} ({len(body)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
