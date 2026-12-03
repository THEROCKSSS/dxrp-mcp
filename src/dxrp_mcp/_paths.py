"""Where the catalog data lives.

In a checkout, use the repo's `spec/` so generated files are authoritative. In
an installed wheel, use the copy under `dxrp_mcp/data/spec/` that
`tools/sync_package_data.py` maintains.
"""

from __future__ import annotations

from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
REPO = PACKAGE.parent.parent
REPO_SPEC = REPO / "spec"
PACKAGE_SPEC = PACKAGE / "data" / "spec"

_IN_CHECKOUT = (REPO / "pyproject.toml").is_file() and (REPO_SPEC / "tools.json").is_file()
SPEC = REPO_SPEC if _IN_CHECKOUT else PACKAGE_SPEC
