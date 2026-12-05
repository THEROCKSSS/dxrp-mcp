#!/usr/bin/env python3
"""Fail when the test suite gains a skip nobody decided on.

The project's rule (see `docs/TESTING.md`) is that a skipped test is a *decision*,
not an accident. This tool runs the suite, groups the skips by reason, and compares
them against `tests/skip_allowlist.json`.

What is enforced:

* every skip **reason** is in the allowlist — a new reason fails the build;
* every allowlist entry carries a decision and an ISO `review_after` date;
* an entry past its `review_after` date fails, so a decision cannot outlive its own
  review date in silence;
* a suite that could not run at all fails as "cannot decide", never as "nothing to do".

What is **not** enforced: the number of skipped tests. `spec/probes.json` legitimately
changes size when the contract is re-extracted, and a gate that breaks on that gets
switched off within a week. The consequence is that the gate is scoped to reasons, not
to individual tests — a new skip that reuses an approved reason passes. That limit is
stated in `docs/TESTING.md` rather than papered over.

Usage:
    python tools/check_skips.py            # gate mode: exit 1 on undecided or overdue
    python tools/check_skips.py --table    # print what is skipped, never fail on content

Exit codes: 0 clean, 1 undecided or overdue, 2 the suite could not be measured.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWLIST = ROOT / "tests" / "skip_allowlist.json"

SKIP_LINE = re.compile(r"^SKIPPED \[(\d+)\] (?P<where>\S+):\s*(?P<reason>.*)$")

EXIT_CLEAN = 0
EXIT_UNDECIDED = 1
EXIT_UNMEASURABLE = 2


def _display(path: Path) -> str:
    """Repo-relative when possible, absolute otherwise.

    An error path must not raise while reporting an error: `relative_to` throws
    ValueError for any path outside the repo, which is exactly the situation a
    caller with an overridden allowlist creates.
    """
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


class Unmeasurable(Exception):
    """The suite did not produce a result this tool can judge."""


def _clean_env() -> dict[str, str]:
    """Environment for the inner run, with the live switch forced off.

    `docs/TESTING.md` tells an engineer to export `DXRP_LIVE=1` to run the live
    checks. If that leaked into the gate, the 76 skipped tests would execute against
    production and — because nothing would be skipped any more — the gate would
    report "nothing to decide" and pass. Removing it is not cosmetic.
    """
    env = dict(os.environ)
    env.pop("DXRP_LIVE", None)
    return env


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
        env=_clean_env(),
    )
    rows: list[tuple[int, str, str]] = []
    for line in proc.stdout.splitlines():
        match = SKIP_LINE.match(line.strip())
        if match:
            rows.append(
                (int(match.group(1)), match.group("where"), match.group("reason").strip())
            )
    if not rows:
        if "SKIPPED [" in proc.stdout:
            raise Unmeasurable(
                "pytest printed SKIPPED lines that none of them parsed — the short-summary "
                "format probably changed, and a silent zero-skip pass would switch this "
                "gate off without anyone noticing."
            )
        if proc.returncode != 0:
            tail = (proc.stdout or proc.stderr or "").strip().splitlines()[-15:]
            raise Unmeasurable(
                f"pytest exited {proc.returncode} and reported no skips, "
                f"so nothing can be judged:\n" + "\n".join(tail)
            )
    elif proc.returncode != 0:
        print(
            f"warning: the inner pytest run exited {proc.returncode}; the skip data may be "
            "partial. The suite's own step is the authority on failures.",
            file=sys.stderr,
        )
    return rows


def load_allowlist() -> list[dict]:
    if not ALLOWLIST.exists():
        raise SystemExit(f"missing allowlist: {ALLOWLIST}")
    document = json.loads(ALLOWLIST.read_text(encoding="utf-8"))
    if "allowed" not in document:
        raise SystemExit(f'{_display(ALLOWLIST)} has no top-level "allowed" list')
    entries = document["allowed"]
    for entry in entries:
        for field in ("reason", "decision", "review_after"):
            if not entry.get(field):
                raise SystemExit(
                    f"allowlist entry missing {field!r}: {entry.get('reason', '<no reason>')}"
                )
        try:
            dt.date.fromisoformat(entry["review_after"])
        except ValueError as exc:
            raise SystemExit(
                f"review_after is not an ISO date: {entry['review_after']!r} ({exc})"
            ) from exc
        # A truthy string would be the permissive branch again, which is the exact
        # footgun the exact-by-default change removed.
        if "prefix" in entry and not isinstance(entry["prefix"], bool):
            raise SystemExit(
                f'"prefix" must be true or false, not {entry["prefix"]!r}: {entry["reason"]}'
            )
    reasons = [entry["reason"] for entry in entries]
    duplicates = sorted({reason for reason in reasons if reasons.count(reason) > 1})
    if duplicates:
        # next(...) would silently shadow every duplicate after the first.
        raise SystemExit("duplicate allowlist reason(s): " + ", ".join(duplicates))
    return entries


def matches(reason: str, entry: dict) -> bool:
    """Match by exact reason unless the entry explicitly opts into a prefix.

    Defaulting to the stricter comparison on purpose: a forgotten field must not turn
    a short reason into a blanket allowlist for everything starting with it.
    """
    if entry.get("prefix"):
        return reason.startswith(entry["reason"])
    return reason == entry["reason"]


def is_overdue(entry: dict, today: dt.date) -> bool:
    return dt.date.fromisoformat(entry["review_after"]) < today


def main() -> int:
    table_only = "--table" in sys.argv
    today = dt.date.today()

    try:
        rows = collect_skips()
    except Unmeasurable as exc:
        print(f"CANNOT DECIDE: {exc}", file=sys.stderr)
        return EXIT_UNMEASURABLE

    entries = load_allowlist()

    if not rows:
        print("no skips reported — nothing to decide")
        return EXIT_CLEAN

    grouped: dict[str, list[tuple[int, str]]] = {}
    for count, where, reason in rows:
        grouped.setdefault(reason, []).append((count, where))

    total = sum(count for count, _, _ in rows)
    undecided: list[str] = []
    overdue: list[str] = []

    print(f"{total} skipped test(s) in {len(grouped)} distinct reason(s)\n")
    for reason, items in sorted(grouped.items(), key=lambda kv: -sum(n for n, _ in kv[1])):
        count = sum(n for n, _ in items)
        entry = next((e for e in entries if matches(reason, e)), None)
        where = ", ".join(sorted({w.split("/")[-1].split("\\")[-1] for _, w in items}))
        if entry is None:
            undecided.append(reason)
            print(f"  [UNDECIDED] {count:>3}  {reason}")
            print(f"              in {where}")
            continue
        late = is_overdue(entry, today)
        if late:
            overdue.append(reason)
        print(f"  [{'OVERDUE' if late else 'ok'}]      {count:>3}  {reason}")
        print(f"              in {where}")
        print(f"              decision: {entry['decision']}")
        print(
            f"              review after: {entry['review_after']}"
            f"{'  <-- PAST DUE' if late else ''}"
        )

    if table_only:
        return EXIT_CLEAN

    failed = False
    if undecided:
        failed = True
        print(
            f"\nFAIL: {len(undecided)} skip reason(s) are not in "
            f"{_display(ALLOWLIST)}.\n"
            "A skip is a decision. Record it — reason, why it is allowed, and when it is\n"
            "next reviewed — or remove the skip.",
            file=sys.stderr,
        )
        for reason in undecided:
            print(f"  - {reason}", file=sys.stderr)
    if overdue:
        failed = True
        print(
            f"\nFAIL: {len(overdue)} decision(s) are past their review date.\n"
            "Re-read the skip, confirm it is still right, and move `review_after` forward —\n"
            "or remove the skip.",
            file=sys.stderr,
        )
        for reason in overdue:
            print(f"  - {reason}", file=sys.stderr)

    if failed:
        return EXIT_UNDECIDED

    print("\nOK: every skip is a recorded, current decision")
    return EXIT_CLEAN


if __name__ == "__main__":
    raise SystemExit(main())
