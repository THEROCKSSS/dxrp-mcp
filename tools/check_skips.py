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
* what was parsed must agree with pytest's own summary count, so a parser change
  cannot quietly report zero skips;
* a suite that could not be measured fails as "cannot decide", never as "nothing to do".

What is **not** enforced: the number of skipped tests. `spec/probes.json` legitimately
changes size when the contract is re-extracted, and a gate that breaks on that gets
switched off within a week. The consequence is that the gate is scoped to reasons, not
to individual tests — a new skip that reuses an approved reason passes. That limit is
stated in `docs/TESTING.md` rather than papered over.

The inner run is isolated from the caller's shell: `DXRP_LIVE`, `PYTEST_ADDOPTS` and
`PYTEST_PLUGINS` are removed. Without that, an engineer who exported `DXRP_LIVE=1`
(exactly as the docs instruct for the live checks) would make this gate execute the
live suite against production and then find no skips to judge.

Usage:
    python tools/check_skips.py            # gate mode: exit 1 on undecided or overdue
    python tools/check_skips.py --table    # print what is skipped; never fail on content

Exit codes: 0 clean, 1 undecided, overdue or an invalid allowlist, 2 the run could
not be judged (the suite did not run, the parser disagreed with pytest's own count,
or it timed out).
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

# `path/to/test.py:167: reason` — the location ends at `:<line>`, so a path may
# contain spaces or backslashes without the reason swallowing part of it.
SKIP_LINE = re.compile(r"^SKIPPED \[(\d+)\] (?P<where>.+?:\d+):\s+(?P<reason>.*)$")
SUMMARY_SKIPPED = re.compile(r"(\d+) skipped")
SUMMARY_RAN = re.compile(r"(\d+) (?:passed|failed|errors?)")
SUMMARY_SHAPE = re.compile(r"\bin (?:\d+(?:\.\d+)?s|\d+:\d{2}(?::\d{2})?)")
SUMMARY_COUNT = re.compile(r"\d+ (?:passed|failed|skipped|errors?|xpassed|xfailed|deselected)")

EXIT_CLEAN = 0
EXIT_UNDECIDED = 1
EXIT_UNMEASURABLE = 2

SUITE_TIMEOUT = 1800


class Unmeasurable(Exception):
    """The suite did not produce a result this tool can judge."""


def _summary_line(stdout: str) -> str:
    """The final run-summary line, where pytest prints its counts.

    Scoping the count regexes to one line matters: a skip reason or test id can
    contain something like "5 skipped", and a whole-stdout search would read that
    as the summary — failing a good run, or hiding a real parse mismatch. Scanning
    backwards for a line that carries both a count and a duration (rather than the
    last non-empty line) keeps the scope when a plugin writes after pytest's
    summary, and ignores a plugin line that has a duration but no counts.
    """
    for line in reversed(stdout.splitlines()):
        candidate = line.strip()
        if (
            candidate
            and SUMMARY_SHAPE.search(candidate)
            and SUMMARY_COUNT.search(candidate)
        ):
            return candidate
    return ""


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


def _clean_env() -> dict[str, str]:
    """Environment for the inner run, with every caller switch that changes what runs."""

    env = dict(os.environ)
    for name in ("DXRP_LIVE", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
        env.pop(name, None)
    return env


def collect_skips() -> list[tuple[int, str, str]]:
    """Run the suite and return (count, location, reason) for every skip group."""
    try:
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
                "--color=no",
            ],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=_clean_env(),
            timeout=SUITE_TIMEOUT,
        )
    except subprocess.TimeoutExpired as exc:
        raise Unmeasurable(
            f"the suite did not finish within {SUITE_TIMEOUT}s; the step is hung, "
            "not passing"
        ) from exc

    rows: list[tuple[int, str, str]] = []
    for line in proc.stdout.splitlines():
        match = SKIP_LINE.match(line.strip())
        if match:
            rows.append(
                (int(match.group(1)), match.group("where"), match.group("reason").strip())
            )

    summary = _summary_line(proc.stdout)
    reported = SUMMARY_SKIPPED.search(summary)
    reported_n = int(reported.group(1)) if reported else None
    parsed_n = sum(count for count, _, _ in rows)

    if not rows:
        if "SKIPPED [" in proc.stdout:
            raise Unmeasurable(
                "pytest printed SKIPPED lines that none of them parsed — the short-summary "
                "format probably changed, and a silent zero-skip pass would switch this "
                "gate off without anyone noticing."
            )
        if reported_n:
            raise Unmeasurable(
                f"the summary reports {reported_n} skipped but none parsed — the parser and "
                "pytest disagree, so this gate cannot be trusted until that is fixed."
            )
        if not SUMMARY_RAN.search(summary):
            raise Unmeasurable(
                "the output carries no run summary, so the suite did not run — a collected-"
                "only or deselected run must not read as a clean pass."
            )
        if proc.returncode != 0:
            tail = (proc.stdout or proc.stderr or "").strip().splitlines()[-15:]
            raise Unmeasurable(
                f"pytest exited {proc.returncode} and reported no skips, "
                f"so nothing can be judged:\n" + "\n".join(tail)
            )
        return rows

    if reported_n is not None and reported_n != parsed_n:
        raise Unmeasurable(
            f"parsed {parsed_n} skips but the summary reports {reported_n} — the parser and "
            "pytest disagree, so this gate cannot be trusted until that is fixed."
        )

    if proc.returncode != 0:
        print(
            f"warning: the inner pytest run exited {proc.returncode}; the skip data may be "
            "partial. The suite's own step is the authority on failures.",
            file=sys.stderr,
        )
    return rows


def load_allowlist() -> list[dict]:
    if not ALLOWLIST.exists():
        raise SystemExit(f"missing allowlist: {ALLOWLIST}")
    try:
        document = json.loads(ALLOWLIST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{_display(ALLOWLIST)} is not valid JSON: {exc}") from exc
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


def entry_for(reason: str, entries: list[dict]) -> dict | None:
    """The entry that decides `reason`, preferring an exact match over a prefix.

    Without the preference, file order decides, and a broad prefix listed above a
    precise entry silently shadows it.
    """
    exact = next(
        (entry for entry in entries if not entry.get("prefix") and matches(reason, entry)),
        None,
    )
    if exact is not None:
        return exact
    return next(
        (entry for entry in entries if entry.get("prefix") and matches(reason, entry)),
        None,
    )


def is_overdue(entry: dict, today: dt.date) -> bool:
    return dt.date.fromisoformat(entry["review_after"]) < today


def main() -> int:
    table_only = "--table" in sys.argv
    today = dt.datetime.now(dt.timezone.utc).date()

    # Validate the allowlist first: a malformed file should fail in milliseconds,
    # not after a full suite run.
    try:
        entries = load_allowlist()
    except SystemExit as exc:
        if not table_only:
            raise
        # `--table` is a reporting mode: say the allowlist is broken, keep printing.
        print(f"note: allowlist problem (ignored in --table mode): {exc}", file=sys.stderr)
        entries = []

    try:
        rows = collect_skips()
    except Unmeasurable as exc:
        print(f"CANNOT DECIDE: {exc}", file=sys.stderr)
        return EXIT_UNMEASURABLE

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
        entry = entry_for(reason, entries)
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
