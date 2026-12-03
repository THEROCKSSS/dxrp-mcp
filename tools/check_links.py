#!/usr/bin/env python3
"""Check relative links in the human and generated docs.

    python tools/check_links.py     # exit 1 on a broken relative link

External URLs are not fetched; only paths that should resolve inside the repo.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [
    ROOT / "README.md",
    ROOT / "ARCHITECTURE.md",
    ROOT / "SECURITY.md",
    ROOT / "CONTRIBUTING.md",
    ROOT / "CHANGELOG.md",
    ROOT / "CODE_OF_CONDUCT.md",
    *sorted((ROOT / "docs").rglob("*.md")),
    *sorted((ROOT / "docs").rglob("*.html")),
]
MD_LINK = re.compile(r'!?\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)')
HTML_LINK = re.compile(r'(?:href|src)="([^"]+)"')
SKIP = ("http://", "https://", "mailto:", "tel:", "data:", "#", "javascript:")


def links_in(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".html":
        return HTML_LINK.findall(text)
    found: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            found.extend(MD_LINK.findall(line))
    return found


def resolve(path: Path, target: str) -> Path | None:
    target = target.strip().strip("<>")
    if not target or target.startswith(SKIP):
        return None
    target = target.split("#", 1)[0].split("?", 1)[0]
    if not target:
        return None
    if target.startswith("/"):
        return (ROOT / target.lstrip("/")).resolve()
    return (path.parent / target).resolve()


def main() -> int:
    missing = [path.relative_to(ROOT) for path in FILES if not path.is_file()]
    if missing:
        for path in missing:
            print(f"missing expected doc: {path}")
        return 1

    checked = 0
    failures: list[tuple[Path, str]] = []
    existing = [path for path in FILES if path.is_file()]
    for path in existing:
        for target in links_in(path):
            resolved = resolve(path, target)
            if resolved is None:
                continue
            checked += 1
            if not resolved.exists():
                failures.append((path, target))
    for path, target in failures:
        print(f"broken: {path.relative_to(ROOT)} -> {target}")
    print(f"checked {checked} relative links across {len(existing)} files")
    if failures:
        return 1
    print("all relative links resolve")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
