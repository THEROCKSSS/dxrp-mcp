#!/usr/bin/env python3
"""Check every route mentioned in the prose docs against the generated contract.

The generated pages cannot drift (they are rendered from the inventory), but the
hand-written pages can — a plan that names a route the API does not have is how a
review finds a real defect. This check fails the build when a doc references a
verb/path pair that is not in spec/inventory.json.

Usage:
    python tools/check_docs.py            # exit 1 on any mismatch
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC_GLOBS = ["README.md", "ROADMAP.md", "HANDOFF.md", "docs/**/*.md"]

# `GET /v1/players`, `POST /v1/players/{steamId}/age`, `DELETE /v1/sanctions/{id}`
ROUTE_RE = re.compile(r"\b(GET|POST|PUT|PATCH|DELETE)\s+`?(/v1/[A-Za-z0-9_{}/.\-]*)`?")


def load_routes() -> set[tuple[str, str]]:
    inv = json.loads((ROOT / "spec" / "inventory.json").read_text(encoding="utf-8"))
    return {(o["verb"], o["path"]) for o in inv["operations"]}


def doc_files() -> list[Path]:
    seen: list[Path] = []
    for pattern in DOC_GLOBS:
        for p in ROOT.glob(pattern):
            if p.is_file() and p not in seen and "endpoints" not in p.parts:
                seen.append(p)
    return seen


def main() -> int:
    routes = load_routes()
    problems: list[str] = []
    checked = 0
    for doc in doc_files():
        for lineno, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
            for verb, path in ROUTE_RE.findall(line):
                checked += 1
                if (verb, path) not in routes:
                    problems.append(f"{doc.relative_to(ROOT)}:{lineno}: {verb} {path}")

    print(f"checked {checked} route references across {len(doc_files())} documents")
    if problems:
        print(f"\n{len(problems)} route(s) not in the contract:")
        for p in problems:
            print("  " + p)
        return 1
    print("every route reference exists in spec/inventory.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
