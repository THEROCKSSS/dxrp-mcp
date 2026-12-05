#!/usr/bin/env python3
"""Fail when the test suite gains a skip nobody decided on.

The project's rule (see `docs/TESTING.md`) is that a skipped test is a *decision*,
not an accident. This tool runs the suite, groups the skips by reason, and compares
them against `tests/skip_allowlist.json`. A reason that is not in the allowlist
fails the build, so adding `pytest.skip(...)` somewhere requires writing down why.

Counts are reported but **not** asserted: the number of live probes legitimately
changes when the API contract is re-extracted, and a gate that breaks on that would
be turned off within a week. The decision is what matters, not the arithmetic.

Usage:
    python tools/check_skips.py            # gate mode (exit 1 on an unknown reason)
    python tools/check_skips.py --table    # just print what is skipped
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWLIST = ROOT / "tests" / "skip_allowlist.json"

SKIP_LINE = re.compile(r"^SKIPPED \[(\d+)\] (?P<where>\S+):\s*(?P<reason>.*)$")


def collect_skips() -> list[tuple[int, str, str]]:
    """Run the suite and return (count, location, reason) for every skip group."""
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-rs",
            "--tb=no",
            "-p",
            "no:cacheprovider",
        ],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    # A failing suite is not this tool's business; the pytest step already gates it.
    rows: list[tuple[int, str, str]] = []
    for line in proc.stdout.splitlines():
        match = SKIP_LINE.match(line.strip())
        if match:
            rows.append(
                (int(match.group(1)), match.group("where"), match.group("reason").strip())
            )
    return rows


def load_allowlist() -> list[dict]:
    if not ALLOWLIST.exists():
        raise SystemExit(f"missing allowlist: {ALLOWLIST}")
    entries = json.loads(ALLOWLIST.read_text(encoding="utf-8"))["allowed"]
    for entry in entries:
        for field in ("reason", "decision", "review_after"):
            if not entry.get(field):
                raise SystemExit(
                    f"allowlist entry missing {field!r}: {entry.get('reason', '<no reason>')}"
                )
    return entries


def matches(reason: str, entry: dict) -> bool:
    if entry.get("exact"):
        return reason == entry["reason"]
    return reason.startswith(entry["reason"])


def main() -> int:
    table_only = "--table" in sys.argv
    rows = collect_skips()
    entries = load_allowlist()

    if not rows:
        print("no skips reported — nothing to decide")
        return 0

    grouped: dict[str, list[tuple[int, str]]] = {}
    for count, where, reason in rows:
        grouped.setdefault(reason, []).append((count, where))

    total = sum(count for count, _, _ in rows)
    unknown: list[str] = []

    print(f"{total} skipped test(s) in {len(grouped)} distinct reason(s)\n")
    for reason, items in sorted(grouped.items(), key=lambda kv: -sum(n for n, _ in kv[1])):
        count = sum(n for n, _ in items)
        entry = next((e for e in entries if matches(reason, e)), None)
        where = ", ".join(sorted({w.split("/")[-1].split("\\")[-1] for _, w in items}))
        if entry is None:
            unknown.append(reason)
            print(f"  [UNDECIDED] {count:>3}  {reason}")
            print(f"              in {where}")
        else:
            print(f"  [ok]        {count:>3}  {reason}")
            print(f"              in {where}")
            print(f"              decision: {entry['decision']}")
            print(f"              review after: {entry['review_after']}")

    if table_only:
        return 0

    if unknown:
        print(
            "\nFAIL: "
            f"{len(unknown)} skip reason(s) are not in {ALLOWLIST.relative_to(ROOT)}.\n"
            "A skip is a decision. Record it — reason, why it is allowed, and when it is\n"
            "next reviewed — or remove the skip.",
            file=sys.stderr,
        )
        for reason in unknown:
            print(f"  - {reason}", file=sys.stderr)
        return 1

    print("\nOK: every skip is a recorded decision")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
