#!/usr/bin/env python3
"""Copy the runtime catalog into the package, or verify it is current.

    python tools/sync_package_data.py            # copy
    python tools/sync_package_data.py --check    # CI: fail on drift
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "spec"
DEST = ROOT / "src" / "dxrp_mcp" / "data" / "spec"
FILES = ("tools.json", "inventory.json", "client_map.json", "openapi.yaml")


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--check" in argv:
        stale = [
            name
            for name in FILES
            if not (DEST / name).is_file()
            or (DEST / name).read_bytes() != (SOURCE / name).read_bytes()
        ]
        if stale:
            print(f"package data out of date: {', '.join(stale)}")
            print("run: python tools/sync_package_data.py")
            return 1
        print("package data is up to date")
        return 0

    DEST.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        shutil.copyfile(SOURCE / name, DEST / name)
    print(f"copied {len(FILES)} files to {DEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
