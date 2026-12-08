"""One local command for everything CI checks before a PR.

    uv run python tools/verify.py

It runs the same gates as `.forgejo/workflows/ci.yaml` (minus the wheel build,
which CI does), stops at the first failure, and prints the command that fixes
it. `--list` shows the gates without running them.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def build_steps(report: Path) -> list[tuple[str, list[str], str]]:
    """(name, command, fix hint) in the order CI runs them."""
    py = sys.executable
    return [
        (
            "ruff",
            [py, "-m", "ruff", "check", "."],
            "Run `uv run ruff check --fix .`, then fix whatever it cannot.",
        ),
        (
            "pytest",
            [py, "-m", "pytest", "--junitxml", str(report)],
            "Run the failing test alone with `uv run pytest <file>::<test> -x -q`.",
        ),
        (
            "skip gate",
            [py, "tools/check_skips.py", "--junitxml", str(report)],
            (
                "A skip is a decision: add the reason to tests/skip_allowlist.json "
                "with a decision and a review date, or remove the skip. See docs/TESTING.md."
            ),
        ),
        (
            "generated: client",
            [py, "tools/gen_client.py", "--check"],
            "Run `uv run python tools/gen_client.py` and commit the result.",
        ),
        (
            "generated: agent docs",
            [py, "tools/build_agent_docs.py", "--check"],
            "Edit AGENTS.md (not CLAUDE.md), then run `uv run python tools/build_agent_docs.py`.",
        ),
        (
            "generated: SVGs",
            [py, "tools/build_svgs.py", "--check"],
            "Run `uv run python tools/build_svgs.py` and commit the SVGs.",
        ),
        (
            "generated: diagrams",
            [py, "tools/build_diagrams.py", "--check"],
            "Run `uv run python tools/build_diagrams.py` and commit the assets.",
        ),
        (
            "generated: tool map",
            [py, "tools/build_map.py", "--check"],
            "Run `uv run python tools/build_map.py` and commit docs/map/index.html.",
        ),
        (
            "generated: official coverage",
            [py, "tools/build_official_coverage.py", "--check"],
            "Run `uv run python tools/build_official_coverage.py` and commit the report.",
        ),
        (
            "generated: package data",
            [py, "tools/sync_package_data.py", "--check"],
            "Run `uv run python tools/sync_package_data.py` and commit src/dxrp_mcp/data/spec/.",
        ),
        (
            "links",
            [py, "tools/check_links.py"],
            "Fix the relative link, or add the missing file; run from the repo root.",
        ),
        (
            "docs routes",
            [py, "tools/check_docs.py"],
            "Every route reference must exist in spec/inventory.json; fix the doc or the spec.",
        ),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the local CI gate.")
    parser.add_argument("--list", action="store_true", help="show the gates and their fixes")
    parser.add_argument(
        "--keep-going",
        action="store_true",
        help="run every gate instead of stopping at the first failure",
    )
    args = parser.parse_args(argv)

    report = Path(tempfile.gettempdir()) / "dxrp-verify.xml"
    report.unlink(missing_ok=True)
    steps = build_steps(report)

    if args.list:
        for index, (name, _, hint) in enumerate(steps, start=1):
            print(f"{index:>2}. {name}\n    {hint}")
        return 0

    failed: list[str] = []
    for index, (name, command, hint) in enumerate(steps, start=1):
        print(f"[{index}/{len(steps)}] {name}")
        result = subprocess.run(command, check=False, cwd=ROOT)
        if result.returncode == 0:
            continue
        failed.append(name)
        print(f"\nFAILED: {name}\nfix: {hint}\n", file=sys.stderr)
        if not args.keep_going:
            report.unlink(missing_ok=True)
            return 1

    report.unlink(missing_ok=True)
    if failed:
        print(f"\n{len(failed)} gate(s) failed: {', '.join(failed)}", file=sys.stderr)
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
