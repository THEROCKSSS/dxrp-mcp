#!/usr/bin/env python3
"""Fail when the test suite gains a skip nobody decided on.

The project's rule (see `docs/TESTING.md`) is that a skipped test is a *decision*,
not an accident. This tool reads pytest's JUnit XML, groups the skips by reason, and
compares them against `tests/skip_allowlist.json`.

What is enforced:

* every skip **reason** is in the allowlist — a new reason fails the build;
* every allowlist entry carries a decision and an ISO `review_after` date;
* an entry past its `review_after` date fails, so a decision cannot outlive its own
  review date in silence;
* what was parsed must agree with the report's own `skipped` count, so a parser
  change cannot quietly report zero skips;
* a suite that could not be measured fails as "cannot decide", never as "nothing to do".

What is **not** enforced: the number of skipped tests. `spec/probes.json` legitimately
changes size when the contract is re-extracted, and a gate that breaks on that gets
switched off within a week. The consequence is that the gate is scoped to reasons, not
to individual tests — a new skip that reuses an approved reason passes. That limit is
stated in `docs/TESTING.md` rather than papered over. An expected failure
(`pytest.mark.xfail`) is reported as a skipped test (`type="pytest.xfail"`); the gate treats every
skipped element the same, so its reason is gated like any other skip. An xfail with no reason has an
empty message, which the gate treats as unmeasurable (exit 2) — give it a reason. An unexpected pass
(`XPASS`) is reported as a pass, not a skip.

When the tool runs the suite itself, the inner run is isolated from the caller's shell:
`DXRP_LIVE`, `DXRP_API_KEY`, `DXRP_TENANT`, `PYTEST_ADDOPTS`, `PYTEST_PLUGINS` and `PYTHONPATH` are
removed. Without that, an engineer who exported `DXRP_LIVE=1` (exactly as the docs instruct for the
live checks) would make this gate execute the live suite against production and then find no skips to
judge, and a caller's `PYTHONPATH` could shadow the project's own dependencies. In CI the caller
passes `--junitxml` with the report the pytest step already wrote, so the suite runs once and no
second run is needed.

Usage:
    python tools/check_skips.py                          # run the suite, then gate
    python tools/check_skips.py --junitxml PATH          # gate on an existing report
    python tools/check_skips.py --table                  # report; never fail on content

Exit codes: 0 clean, 1 undecided, overdue or an invalid allowlist, 2 the run could
not be judged (no report, an unreadable report, parsed skips disagreeing with the
report's count, or a timeout). `--table` always exits 0 unless the run cannot be
measured (2); it is a report, not a gate.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWLIST = ROOT / "tests" / "skip_allowlist.json"

# `<path>:<line>: <reason>` — the location ends at `:<line>`, so a Windows drive
# letter or a colon inside the reason cannot swallow the location.
JUNIT_LOCATION = re.compile(r"^(?P<where>.+?):(?P<line>\d+):\s+(?P<reason>.*)$")

EXIT_CLEAN = 0
EXIT_UNDECIDED = 1
EXIT_UNMEASURABLE = 2

SUITE_TIMEOUT = 1800


class Unmeasurable(Exception):
    """The suite did not produce a result this tool can judge."""


class AllowlistError(Exception):
    """The allowlist is missing, malformed, or internally inconsistent."""


def _parse_junit(path: Path) -> list[tuple[int, str, str]]:
    """Read pytest's JUnit XML into (count, location, reason) skip groups."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        raise Unmeasurable(f"{_display(path)} is not a readable JUnit report: {exc}") from exc

    suites = [
        suite for suite in root.iter("testsuite") if suite.find("testsuite") is None
    ]
    if not suites:
        raise Unmeasurable(f"{_display(path)} is not a pytest JUnit report: no <testsuite>")

    try:
        tests = sum(int(suite.get("tests") or 0) for suite in suites)
        skipped = sum(int(suite.get("skipped") or 0) for suite in suites)
        failed = sum(
            int(suite.get("failures") or 0) + int(suite.get("errors") or 0) for suite in suites
        )
    except (TypeError, ValueError) as exc:
        raise Unmeasurable(
            f"{_display(path)} has non-numeric test counts; the report cannot be judged."
        ) from exc
    cases = list(root.iter("testcase"))

    if tests == 0 or not cases:
        raise Unmeasurable(
            "the report contains no tests; a collected-only, deselected or empty run "
            "must not read as a clean pass."
        )
    # This invariant assumes unmodified pytest JUnit output: a plugin that adds
    # testcase elements without bumping the suite's `tests` counter trips it.
    if len(cases) != tests:
        raise Unmeasurable(
            f"the report lists {len(cases)} test case(s) but its testsuite says {tests} — "
            "the report and its own counts disagree. A rerun plugin that adds <testcase> "
            "elements without bumping `tests` is the usual cause; do not add one without "
            "updating this gate."
        )

    grouped: dict[tuple[str, str], int] = {}
    for case in cases:
        skipped_el = case.find("skipped")
        if skipped_el is None:
            continue
        reason = (skipped_el.get("message") or "").strip()
        if not reason:
            raise Unmeasurable(
                f"a skipped test carries no reason: "
                f"{case.get('classname', '?')}.{case.get('name', '?')}"
            )
        where = case.get("classname") or case.get("file") or "<unknown>"
        location = JUNIT_LOCATION.match((skipped_el.text or "").strip())
        if location:
            where = f"{_display(Path(location.group('where')))}:{location.group('line')}"
        grouped[(where, reason)] = grouped.get((where, reason), 0) + 1

    parsed = sum(grouped.values())
    if parsed != skipped:
        raise Unmeasurable(
            f"parsed {parsed} skip(s) but the report says {skipped} — the parser and "
            "pytest disagree, so this gate cannot be trusted until that is fixed."
        )
    if failed and not grouped:
        raise Unmeasurable(
            f"the report records {failed} failure(s)/error(s) and no skips, so nothing "
            "can be judged; the suite's own step is the authority on failures."
        )
    if failed:
        print(
            f"warning: the report records {failed} failure(s)/error(s); the skip data may "
            "be partial. The suite's own step is the authority on failures.",
            file=sys.stderr,
        )
    return [(count, where, reason) for (where, reason), count in grouped.items()]


def _display(path: Path) -> str:
    """Repo-relative when possible, absolute otherwise.

    An error path must not raise while reporting an error: `relative_to` throws
    ValueError for any path outside the repo, which is exactly the situation a
    caller with an overridden allowlist creates.
    """
    try:
        return str(path.relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def _clean_env() -> dict[str, str]:
    """Environment for the inner run, with every caller switch that changes what runs."""

    env = dict(os.environ)
    for name in (
        "DXRP_LIVE",
        "DXRP_API_KEY",
        "DXRP_TENANT",
        "PYTEST_ADDOPTS",
        "PYTEST_PLUGINS",
        "PYTHONPATH",
    ):
        env.pop(name, None)
    return env


def collect_skips(junit_path: Path | None = None) -> list[tuple[int, str, str]]:
    """Read an existing JUnit report, or run the suite into one."""
    if junit_path is not None:
        return _parse_junit(Path(junit_path))

    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "pytest.xml"
        try:
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-q",
                    "--tb=no",
                    "-p",
                    "no:cacheprovider",
                    "--color=no",
                    f"--junitxml={report}",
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

        if not report.exists():
            tail = (proc.stdout or proc.stderr or "").strip().splitlines()[-15:]
            raise Unmeasurable(
                f"pytest exited {proc.returncode} without writing a JUnit report, so the "
                "run cannot be judged:\n"
                + "\n".join(tail)
                + "\n\nPass --junitxml with a report from a run that wrote one, or sync "
                "the dev dependencies so `sys.executable -m pytest` works."
            )
        return _parse_junit(report)


def load_allowlist() -> list[dict]:
    if not ALLOWLIST.exists():
        raise AllowlistError(f"missing allowlist: {ALLOWLIST}")
    try:
        document = json.loads(ALLOWLIST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise AllowlistError(f"{_display(ALLOWLIST)} is not valid JSON: {exc}") from exc
    if "allowed" not in document:
        raise AllowlistError(f'{_display(ALLOWLIST)} has no top-level "allowed" list')
    entries = document["allowed"]
    if not isinstance(entries, list):
        raise AllowlistError(
            f'{_display(ALLOWLIST)} "allowed" must be a list, not {type(entries).__name__}'
        )
    for entry in entries:
        if not isinstance(entry, dict):
            raise AllowlistError(
                f"allowlist entry must be an object, not {type(entry).__name__}: {entry!r}"
            )
        unknown = set(entry) - {"reason", "decision", "review_after", "prefix", "note", "issue"}
        if unknown:
            raise AllowlistError(
                "unknown allowlist field(s) "
                f"{', '.join(sorted(unknown))}: {entry.get('reason', '<no reason>')}"
            )
        for field in ("reason", "decision", "review_after"):
            if not entry.get(field):
                raise AllowlistError(
                    f"allowlist entry missing {field!r}: {entry.get('reason', '<no reason>')}"
                )
        try:
            dt.date.fromisoformat(entry["review_after"])
        except ValueError as exc:
            raise AllowlistError(
                f"review_after is not an ISO date: {entry['review_after']!r} ({exc})"
            ) from exc
        # A truthy string would be the permissive branch again, which is the exact
        # footgun the exact-by-default change removed.
        if "prefix" in entry and not isinstance(entry["prefix"], bool):
            raise AllowlistError(
                f'"prefix" must be true or false, not {entry["prefix"]!r}: {entry["reason"]}'
            )
    reasons = [entry["reason"] for entry in entries]
    duplicates = sorted({reason for reason in reasons if reasons.count(reason) > 1})
    if duplicates:
        # next(...) would silently shadow every duplicate after the first.
        raise AllowlistError("duplicate allowlist reason(s): " + ", ".join(duplicates))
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
    """A review date is inclusive: the entry is overdue the day after it."""
    return dt.date.fromisoformat(entry["review_after"]) < today


def _unused(entries: list[dict], rows: list[tuple[int, str, str]]) -> list[dict]:
    """Entries that are not the deciding entry for any observed reason."""
    # Identity is deliberate: entry_for() returns an object from `entries`, so this
    # asks "was this entry the deciding one?", not "does its text appear somewhere?".
    return [
        entry
        for entry in entries
        if not any(entry_for(reason, entries) is entry for _, _, reason in rows)
    ]


def _print_unused(
    entries: list[dict], rows: list[tuple[int, str, str]], today: dt.date
) -> None:
    """Report decisions that no current skip uses. Never fails; counts drift."""
    unused = _unused(entries, rows)
    if not unused:
        return
    noun = "entry" if len(unused) == 1 else "entries"
    verb = "matches" if len(unused) == 1 else "match"
    print(f"\n  [unused]  {len(unused)} allowlist {noun} {verb} no current skip:")
    for entry in unused:
        late = "  <-- PAST DUE" if is_overdue(entry, today) else ""
        print(f"            {entry['reason']}{late}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fail when the test suite gains a skip nobody decided on."
    )
    parser.add_argument(
        "--table",
        action="store_true",
        help="print the skip table (including unused decisions); never fail on content",
    )
    parser.add_argument(
        "--junitxml",
        type=Path,
        metavar="PATH",
        help="read pytest's JUnit XML instead of running the suite",
    )
    # `--junitxml` reads a file the caller names. CI deletes it first and passes only
    # the report its own pytest step wrote; a hand-supplied report is not authenticated.
    args = parser.parse_args(argv)
    table_only = args.table
    today = dt.datetime.now(dt.timezone.utc).date()

    # Validate the allowlist first: a malformed file should fail in milliseconds,
    # not after a full suite run.
    allowlist_ok = True
    try:
        entries = load_allowlist()
    except AllowlistError as exc:
        if not table_only:
            print(f"FAIL: {exc}", file=sys.stderr)
            return EXIT_UNDECIDED
        # `--table` is a reporting mode: say the allowlist is broken, keep printing.
        print(f"note: allowlist problem (ignored in --table mode): {exc}", file=sys.stderr)
        allowlist_ok = False
        entries = []

    try:
        rows = collect_skips(args.junitxml)
    except Unmeasurable as exc:
        print(f"CANNOT DECIDE: {exc}", file=sys.stderr)
        return EXIT_UNMEASURABLE

    if not rows:
        if table_only:
            print("no skips reported — nothing to decide")
            _print_unused(entries, rows, today)
            return EXIT_CLEAN if allowlist_ok else EXIT_UNMEASURABLE
        if entries:
            print(
                f"CANNOT DECIDE: the report contains no skips but the allowlist records "
                f"{len(entries)} decision(s). A live run that executed every test, a "
                "deselected run, or a deleted skip all look like this; the gate will not "
                "call it clean.",
                file=sys.stderr,
            )
            return EXIT_UNMEASURABLE
        print("no skips reported — nothing to decide")
        return EXIT_CLEAN

    by_reason: dict[str, list[tuple[int, str]]] = {}
    for count, where, reason in rows:
        by_reason.setdefault(reason, []).append((count, where))

    total = sum(count for count, _, _ in rows)
    undecided: list[str] = []
    # An entry can outlive its review date without being used by a current skip.
    overdue = [entry["reason"] for entry in entries if is_overdue(entry, today)]

    print(f"{total} skipped test(s) in {len(by_reason)} distinct reason(s)\n")
    for reason, items in sorted(by_reason.items(), key=lambda kv: -sum(n for n, _ in kv[1])):
        count = sum(n for n, _ in items)
        where = ", ".join(sorted({w for _, w in items}))
        if not allowlist_ok:
            print(f"  [allowlist broken] {count:>3}  {reason}")
            print(f"              in {where}")
            continue
        entry = entry_for(reason, entries)
        if entry is None:
            undecided.append(reason)
            print(f"  [UNDECIDED] {count:>3}  {reason}")
            print(f"              in {where}")
            continue
        late = is_overdue(entry, today)
        print(f"  [{'OVERDUE' if late else 'ok'}]      {count:>3}  {reason}")
        print(f"              in {where}")
        print(f"              decision: {entry['decision']}")
        print(
            f"              review after: {entry['review_after']}"
            f"{'  <-- PAST DUE' if late else ''}"
        )

    if table_only:
        _print_unused(entries, rows, today)
        return EXIT_CLEAN if allowlist_ok else EXIT_UNMEASURABLE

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
