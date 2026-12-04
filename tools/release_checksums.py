#!/usr/bin/env python3
"""Write or verify SHA256SUMS for the built release artifacts.

    python tools/release_checksums.py            # write dist/SHA256SUMS
    python tools/release_checksums.py --check    # verify it is current
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
VERSION_FILE = ROOT / "src" / "dxrp_mcp" / "_version.py"
TARGET = DIST / "SHA256SUMS"


def current_version() -> str:
    match = re.search(r'__version__\s*=\s*"([^"]+)"', VERSION_FILE.read_text(encoding="utf-8"))
    if not match:
        raise SystemExit(f"no __version__ in {VERSION_FILE}")
    return match.group(1)


def artifact_hashes() -> dict[str, str]:
    version = current_version()
    files = sorted(
        p
        for p in (DIST.iterdir() if DIST.is_dir() else [])
        if p.is_file() and p.suffix in (".whl", ".gz") and f"-{version}" in p.name
    )
    if not files:
        raise SystemExit(f"no {version} wheel or sdist in dist/; run: uv build")
    return {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in files
    }


def render(hashes: dict[str, str]) -> str:
    return "".join(f"{digest}  {name}\n" for name, digest in hashes.items())


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    text = render(artifact_hashes())
    if "--check" in argv:
        if not TARGET.is_file() or TARGET.read_text(encoding="utf-8") != text:
            print("SHA256SUMS is stale; run: python tools/release_checksums.py")
            return 1
        print("SHA256SUMS is up to date")
        return 0
    TARGET.write_text(text, encoding="utf-8")
    print(f"wrote {TARGET.relative_to(ROOT)} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
