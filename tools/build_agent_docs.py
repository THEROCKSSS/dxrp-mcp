#!/usr/bin/env python3
"""Generate CLAUDE.md from AGENTS.md so the two cannot drift.

    python tools/build_agent_docs.py
    python tools/build_agent_docs.py --check
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "AGENTS.md"
TARGET = ROOT / "CLAUDE.md"
HEADER = (
    "<!-- GENERATED FROM AGENTS.md BY tools/build_agent_docs.py — DO NOT EDIT. -->\n"
    "<!-- Edit AGENTS.md, then run: python tools/build_agent_docs.py -->\n\n"
)


def render() -> str:
    return HEADER + SOURCE.read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    text = render()
    if "--check" in argv:
        if not TARGET.is_file() or TARGET.read_text(encoding="utf-8") != text:
            print("CLAUDE.md is out of date; run: python tools/build_agent_docs.py")
            return 1
        print("CLAUDE.md is up to date")
        return 0
    TARGET.write_text(text, encoding="utf-8")
    print(f"wrote {TARGET.relative_to(ROOT)} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
