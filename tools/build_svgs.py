#!/usr/bin/env python3
"""Generate the repo's SVG artwork from the catalog — deterministic, no network.

    assets/banner.svg   the header card: what this is, and the numbers
    assets/tools.svg    the tool distribution, one bar per group

Same conventions as the profile repo's generated SVGs: dark ground, dot grid,
monospace labels, one accent rule, and byte-identical output for the same input
so a diff means the *data* changed.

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
ACCENT_2 = "#d29922"
READ = "#3fb950"
WRITE = "#f0883e"

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"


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


def tools_chart(catalog: dict) -> str:
    rows = catalog["groups"]
    w = 1200
    top = 118
    row_h = 38
    h = top + row_h * len(rows) + 56
    out = head(w, h, "DXRP MCP tool distribution by group")
    out += [
        '<text class="mono ttl" x="64" y="58">TOOLS BY GROUP</text>',
        (f'<text class="mono sub" x="64" y="86">Read and write operations per domain; '
        f'{catalog["totals"]["tools"]} in total.</text>'),
    ]
    max_count = max(len(g["tools"]) for g in rows)
    bar_x = 380
    bar_max = 620
    y = top
    for g in rows:
        n = len(g["tools"])
        read_w = bar_max * (g["read"] / max_count)
        write_w = bar_max * (g["write"] / max_count)
        out += [
            f'<text class="mono row" x="64" y="{y + 15}">{escape(g["name"])}</text>',
            f'<text class="mono cnt" x="{bar_x - 18}" y="{y + 15}" text-anchor="end">{n}</text>',
            f'<rect x="{bar_x}" y="{y + 2}" width="{read_w:.1f}" height="12" fill="{READ}" opacity="0.85"/>',
            f'<rect x="{bar_x + read_w:.1f}" y="{y + 2}" width="{write_w:.1f}" height="12" fill="{WRITE}" opacity="0.85"/>',
            (f'<text class="mono lbl" x="{bar_x + read_w + write_w + 14:.1f}" y="{y + 13}">'
            f'{g["read"]}r · {g["write"]}w</text>'),
        ]
        y += row_h
    out += [
        f'<line x1="64" y1="{h - 40}" x2="{w - 64}" y2="{h - 40}" stroke="{FAINT}" stroke-width="1"/>',
        (f'<text class="mono lbl" x="64" y="{h - 18}">'
        f'<tspan fill="{READ}">■</tspan> read   <tspan fill="{WRITE}">■</tspan> write   ·   '
        f'generated by tools/build_svgs.py from spec/tools.json</text>'),
    ]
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
