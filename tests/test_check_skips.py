"""Unit tests for tools/check_skips.py.

The tool itself was proved by hand when it was written; these keep that proof. They
cover the JUnit parsing, the strict-by-default matching, the allowlist contract and the
overdue rule — the four places a future edit is most likely to loosen a gate that
nobody notices got looser.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
from xml.sax.saxutils import escape, quoteattr

import pytest

from tests import _live

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("check_skips", ROOT / "tools" / "check_skips.py")
assert SPEC and SPEC.loader
check_skips = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_skips)


def _report(
    path: Path,
    skipped: list[tuple[str, str]] | None = None,
    *,
    tests: int | None = None,
    skipped_attr: int | None = None,
    failures: int = 0,
    errors: int = 0,
    extra_cases: int = 0,
    skip_type: str = "pytest.skip",
) -> Path:
    """Write a pytest-shaped JUnit report and return its path."""
    skipped = skipped or []
    total = len(skipped) + extra_cases if tests is None else tests
    reported = len(skipped) if skipped_attr is None else skipped_attr
    cases = []
    for where, reason in skipped:
        cases.append(
            '<testcase classname="tests.test_x" name="test_case">'
            f'<skipped type={quoteattr(skip_type)} message={quoteattr(reason)}>'
            f"{escape(where)}: {escape(reason)}</skipped></testcase>"
        )
    for index in range(extra_cases):
        cases.append(f'<testcase classname="tests.test_x" name="test_pass_{index}" />')
    xml = (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<testsuites><testsuite name="pytest tests" '
        f'tests="{total}" skipped="{reported}" failures="{failures}" errors="{errors}" '
        'time="1.0">' + "".join(cases) + "</testsuite></testsuites>"
    )
    path.write_text(xml, encoding="utf-8")
    return path


def test_match_is_exact_by_default():
    entry = {"reason": "set DXRP_LIVE=1"}
    assert check_skips.matches("set DXRP_LIVE=1", entry)
    # A longer reason that merely starts with the entry must NOT match.
    assert not check_skips.matches("set DXRP_LIVE=1 and something else", entry)


def test_match_opts_into_prefix_explicitly():
    entry = {"reason": "set DXRP_LIVE=1", "prefix": True}
    assert check_skips.matches("set DXRP_LIVE=1 and something else", entry)
    assert not check_skips.matches("something else entirely", entry)


def test_overdue_compares_against_the_supplied_today():
    entry = {"review_after": "2026-12-05"}
    assert check_skips.is_overdue(entry, dt.date(2026, 12, 6))
    assert not check_skips.is_overdue(entry, dt.date(2026, 12, 5))
    assert not check_skips.is_overdue(entry, dt.date(2026, 12, 4))


def test_the_committed_allowlist_is_valid():
    try:
        entries = check_skips.load_allowlist()
    except check_skips.AllowlistError as exc:
        # load_allowlist raises check_skips.AllowlistError; letting it escape would abort the whole
        # session instead of reporting this as the single failing test.
        pytest.fail(f"the committed allowlist is invalid: {exc}")
    assert entries, "the allowlist must decide something"


def test_missing_allowed_key_is_a_clean_error(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text('{"allowed_typo": []}', encoding="utf-8")
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(check_skips.AllowlistError, match="no top-level"):
        check_skips.load_allowlist()


def test_allowed_must_be_a_list(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text('{"allowed": "x"}', encoding="utf-8")
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(check_skips.AllowlistError, match="must be a list"):
        check_skips.load_allowlist()


def test_allowlist_entries_must_be_objects(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text('{"allowed": ["x"]}', encoding="utf-8")
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(check_skips.AllowlistError, match="must be an object"):
        check_skips.load_allowlist()


def test_invalid_json_is_a_clean_error(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text("{not json", encoding="utf-8")
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(check_skips.AllowlistError, match="not valid JSON"):
        check_skips.load_allowlist()


def test_bad_review_date_is_a_clean_error(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text(
        '{"allowed": [{"reason": "r", "decision": "d", "review_after": "soon"}]}',
        encoding="utf-8",
    )
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(check_skips.AllowlistError, match="not an ISO date"):
        check_skips.load_allowlist()


def test_prefix_must_be_a_boolean(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text(
        json.dumps(
            {"allowed": [{"reason": "r", "decision": "d", "review_after": "2999-01-01", "prefix": "false"}]}
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(check_skips.AllowlistError, match="must be true or false"):
        check_skips.load_allowlist()


def test_unknown_allowlist_fields_are_rejected(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text(
        json.dumps(
            {
                "allowed": [
                    {
                        "reason": "r",
                        "decision": "d",
                        "review_after": "2999-01-01",
                        "expected": 74,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(check_skips.AllowlistError, match="unknown allowlist field"):
        check_skips.load_allowlist()


def test_duplicate_reasons_are_rejected(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text(
        json.dumps(
            {
                "allowed": [
                    {"reason": "r", "decision": "d", "review_after": "2999-01-01"},
                    {"reason": "r", "decision": "other", "review_after": "2999-01-01"},
                ]
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(check_skips.AllowlistError, match="duplicate allowlist reason"):
        check_skips.load_allowlist()


def test_clean_env_scrubs_the_live_switch(monkeypatch):
    monkeypatch.setenv("DXRP_LIVE", "1")
    monkeypatch.setenv("DXRP_API_KEY", "placeholder")
    monkeypatch.setenv("DXRP_TENANT", "placeholder")
    monkeypatch.setenv("PYTHONPATH", "/somewhere/else")
    env = check_skips._clean_env()
    # The gate must never run the live suite: it would hit production and report no skips.
    assert "DXRP_LIVE" not in env
    assert "DXRP_API_KEY" not in env
    assert "DXRP_TENANT" not in env
    assert "PYTHONPATH" not in env


def test_live_reason_constants_are_in_the_allowlist():
    """The reason strings live in tests/_live.py; the allowlist must agree byte for byte."""
    try:
        entries = {entry["reason"] for entry in check_skips.load_allowlist()}
    except check_skips.AllowlistError as exc:
        pytest.fail(f"the committed allowlist is invalid: {exc}")
    assert _live.LIVE_REASON in entries
    assert _live.LIVE_CALL_REASON in entries


def test_exact_match_beats_a_prefix_listed_first():
    entries = [
        {"reason": "set DXRP", "prefix": True, "decision": "broad", "review_after": "2999-01-01"},
        {"reason": "set DXRP_LIVE=1", "decision": "precise", "review_after": "2999-01-01"},
    ]
    chosen = check_skips.entry_for("set DXRP_LIVE=1", entries)
    assert chosen is not None and chosen["decision"] == "precise"


# ---------------------------------------------------------------- JUnit parsing


def test_collect_skips_groups_skips_by_location_and_reason(tmp_path):
    path = _report(
        tmp_path / "junit.xml",
        [
            ("tests/a.py:1", "same"),
            ("tests/a.py:1", "same"),
            ("tests/b.py:2", "other"),
        ],
    )
    rows = check_skips.collect_skips(path)
    assert sorted(rows) == [
        (1, "tests/b.py:2", "other"),
        (2, "tests/a.py:1", "same"),
    ]


def test_location_parsing_stops_at_the_first_line_number(tmp_path):
    """A reason containing ': 42: ' must not be mistaken for the location."""
    path = _report(tmp_path / "junit.xml", [("tests/a.py:1", "flaky: 42: retries")])
    assert check_skips.collect_skips(path) == [(1, "tests/a.py:1", "flaky: 42: retries")]


def test_collect_skips_counts_an_expected_failure_as_a_skip(tmp_path):
    path = _report(
        tmp_path / "junit.xml",
        [("tests/a.py:1", "expected failure")],
        skip_type="pytest.xfail",
    )
    assert check_skips.collect_skips(path) == [(1, "tests/a.py:1", "expected failure")]


def test_collect_skips_accepts_an_existing_report_without_running_pytest(tmp_path, monkeypatch):
    path = _report(tmp_path / "junit.xml", [("tests/a.py:1", "a reason")])

    def boom(*args, **kwargs):
        raise AssertionError("pytest must not run when --junitxml is supplied")

    monkeypatch.setattr(check_skips.subprocess, "run", boom)
    assert check_skips.collect_skips(path) == [(1, "tests/a.py:1", "a reason")]


def test_collect_skips_runs_pytest_into_a_report_and_scrubs_the_env(monkeypatch, tmp_path):
    """Pins the call site, not just _clean_env — deleting env= must fail here."""
    monkeypatch.setenv("DXRP_LIVE", "1")
    monkeypatch.setenv("DXRP_API_KEY", "placeholder")
    monkeypatch.setenv("DXRP_TENANT", "placeholder")
    monkeypatch.setenv("PYTEST_ADDOPTS", "--co")
    monkeypatch.setenv("PYTEST_PLUGINS", "something")
    monkeypatch.setenv("PYTHONPATH", "/somewhere/else")
    source = _report(tmp_path / "source.xml", [("tests/test_x.py:9", "a reason")])
    xml = source.read_bytes()
    seen: dict = {}

    def fake(*args, **kwargs):
        seen["args"] = args
        seen.update(kwargs)
        target = next(arg for arg in args[0] if arg.startswith("--junitxml="))
        Path(target.split("=", 1)[1]).write_bytes(xml)
        return SimpleNamespace(stdout="", stderr="", returncode=0)

    monkeypatch.setattr(check_skips.subprocess, "run", fake)
    rows = check_skips.collect_skips()

    assert rows == [(1, "tests/test_x.py:9", "a reason")]
    assert "DXRP_LIVE" not in seen["env"]
    assert "DXRP_API_KEY" not in seen["env"]
    assert "DXRP_TENANT" not in seen["env"]
    assert "PYTEST_ADDOPTS" not in seen["env"]
    assert "PYTEST_PLUGINS" not in seen["env"]
    assert "PYTHONPATH" not in seen["env"]
    assert seen["encoding"] == "utf-8"
    assert "--color=no" in seen["args"][0]
    assert any(arg.startswith("--junitxml=") for arg in seen["args"][0])


def test_collect_skips_rejects_a_run_without_a_report(monkeypatch):
    monkeypatch.setattr(
        check_skips.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(stdout="boom", stderr="", returncode=1),
    )
    with pytest.raises(check_skips.Unmeasurable, match="without writing a JUnit report"):
        check_skips.collect_skips()


def test_collect_skips_rejects_non_numeric_counts(tmp_path):
    path = tmp_path / "junit.xml"
    path.write_text(
        '<testsuites><testsuite tests="many" skipped="0" failures="0" errors="0" />'
        "</testsuites>",
        encoding="utf-8",
    )
    with pytest.raises(check_skips.Unmeasurable, match="non-numeric test counts"):
        check_skips.collect_skips(path)


def test_collect_skips_handles_nested_suites(tmp_path):
    path = tmp_path / "junit.xml"
    path.write_text(
        '<testsuites><testsuite tests="0" skipped="0" failures="0" errors="0">'
        '<testsuite tests="1" skipped="1" failures="0" errors="0">'
        '<testcase classname="tests.test_x" name="test_case">'
        '<skipped type="pytest.skip" message="a reason">tests/a.py:1: a reason</skipped>'
        "</testcase></testsuite></testsuite></testsuites>",
        encoding="utf-8",
    )
    assert check_skips.collect_skips(path) == [(1, "tests/a.py:1", "a reason")]


def test_collect_skips_rejects_a_report_with_no_tests(tmp_path):
    path = _report(tmp_path / "junit.xml", [], tests=0)
    with pytest.raises(check_skips.Unmeasurable, match="contains no tests"):
        check_skips.collect_skips(path)


def test_collect_skips_rejects_a_report_whose_tests_and_cases_disagree(tmp_path):
    path = _report(tmp_path / "junit.xml", [("tests/a.py:1", "a reason")], tests=2)
    with pytest.raises(check_skips.Unmeasurable, match="lists 1 test case"):
        check_skips.collect_skips(path)


def test_collect_skips_rejects_a_skip_without_a_reason(tmp_path):
    path = _report(tmp_path / "junit.xml", [("tests/a.py:1", "")])
    with pytest.raises(check_skips.Unmeasurable, match="carries no reason"):
        check_skips.collect_skips(path)


def test_collect_skips_rejects_a_count_mismatch(tmp_path):
    path = _report(tmp_path / "junit.xml", [("tests/a.py:1", "a reason")], skipped_attr=2)
    with pytest.raises(check_skips.Unmeasurable, match="parsed 1 skip"):
        check_skips.collect_skips(path)


def test_collect_skips_rejects_a_red_report_with_no_skips(tmp_path):
    path = _report(tmp_path / "junit.xml", [], tests=1, failures=1, extra_cases=1)
    with pytest.raises(check_skips.Unmeasurable, match="records 1 failure"):
        check_skips.collect_skips(path)


def test_collect_skips_warns_on_a_red_report_with_skips(tmp_path, capsys):
    path = _report(tmp_path / "junit.xml", [("tests/a.py:1", "a reason")], failures=1)
    rows = check_skips.collect_skips(path)
    assert rows == [(1, "tests/a.py:1", "a reason")]
    assert "warning" in capsys.readouterr().err


def test_collect_skips_rejects_unreadable_xml(tmp_path):
    path = tmp_path / "junit.xml"
    path.write_text("<not xml", encoding="utf-8")
    with pytest.raises(check_skips.Unmeasurable, match="not a readable JUnit report"):
        check_skips.collect_skips(path)


def test_collect_skips_rejects_a_missing_report(tmp_path):
    with pytest.raises(check_skips.Unmeasurable, match="not a readable JUnit report"):
        check_skips.collect_skips(tmp_path / "missing.xml")


def test_collect_skips_rejects_a_non_junit_root(tmp_path):
    path = tmp_path / "junit.xml"
    path.write_text("<root />", encoding="utf-8")
    with pytest.raises(check_skips.Unmeasurable, match="no <testsuite>"):
        check_skips.collect_skips(path)


# ---------------------------------------------------------------- exit codes


def _stub(monkeypatch, rows, entries):
    monkeypatch.setattr(check_skips, "collect_skips", lambda junit_path=None: rows)
    monkeypatch.setattr(check_skips, "load_allowlist", lambda: entries)


def test_main_returns_zero_when_the_decision_is_current(monkeypatch):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "a decided reason")],
        [{"reason": "a decided reason", "decision": "d", "review_after": "2999-01-01"}],
    )
    assert check_skips.main([]) == check_skips.EXIT_CLEAN


def test_gate_rejects_no_skips_while_decisions_exist(monkeypatch, capsys):
    _stub(
        monkeypatch,
        [],
        [{"reason": "orphaned decision", "decision": "d", "review_after": "2999-01-01"}],
    )
    assert check_skips.main([]) == check_skips.EXIT_UNMEASURABLE
    assert "CANNOT DECIDE" in capsys.readouterr().err


def test_gate_allows_no_skips_when_the_allowlist_is_empty(monkeypatch, capsys):
    _stub(monkeypatch, [], [])
    assert check_skips.main([]) == check_skips.EXIT_CLEAN
    assert "nothing to decide" in capsys.readouterr().out


def test_gate_rejects_an_unused_entry_past_its_review_date(monkeypatch, capsys):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "a used reason")],
        [
            {"reason": "a used reason", "decision": "d", "review_after": "2999-01-01"},
            {"reason": "an orphaned reason", "decision": "d", "review_after": "2000-01-01"},
        ],
    )
    assert check_skips.main([]) == check_skips.EXIT_UNDECIDED
    assert "an orphaned reason" in capsys.readouterr().err


def test_gate_allows_an_unused_entry_that_is_still_current(monkeypatch):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "a used reason")],
        [
            {"reason": "a used reason", "decision": "d", "review_after": "2999-01-01"},
            {"reason": "an orphaned reason", "decision": "d", "review_after": "2999-01-01"},
        ],
    )
    assert check_skips.main([]) == check_skips.EXIT_CLEAN


def test_table_marks_a_broken_allowlist(monkeypatch, capsys, tmp_path):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text("{not json", encoding="utf-8")
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    monkeypatch.setattr(
        check_skips, "collect_skips", lambda junit_path=None: [(1, "tests/a.py:1", "a reason")]
    )
    assert check_skips.main(["--table"]) == check_skips.EXIT_UNMEASURABLE
    captured = capsys.readouterr()
    assert "[allowlist broken]" in captured.out
    assert "note: allowlist problem" in captured.err


def test_main_returns_one_for_an_undecided_reason(monkeypatch):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "nobody decided this")],
        [{"reason": "a decided reason", "decision": "d", "review_after": "2999-01-01"}],
    )
    assert check_skips.main([]) == check_skips.EXIT_UNDECIDED


def test_main_returns_one_when_a_decision_is_overdue(monkeypatch):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "a stale reason")],
        [{"reason": "a stale reason", "decision": "d", "review_after": "2020-01-01"}],
    )
    assert check_skips.main([]) == check_skips.EXIT_UNDECIDED


def test_main_returns_two_when_the_suite_cannot_be_measured(monkeypatch):
    def boom(junit_path=None):
        raise check_skips.Unmeasurable("pytest would not start")

    monkeypatch.setattr(check_skips, "collect_skips", boom)
    assert check_skips.main([]) == check_skips.EXIT_UNMEASURABLE


def test_main_validates_the_allowlist_before_running_the_suite(monkeypatch):
    order: list[str] = []

    def load():
        order.append("allowlist")
        return []

    def collect(junit_path=None):
        order.append("suite")
        return []

    monkeypatch.setattr(check_skips, "load_allowlist", load)
    monkeypatch.setattr(check_skips, "collect_skips", collect)
    assert check_skips.main([]) == check_skips.EXIT_CLEAN
    assert order == ["allowlist", "suite"]


def test_table_reports_unused_allowlist_entries(monkeypatch, capsys):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "used reason")],
        [
            {"reason": "used reason", "decision": "d", "review_after": "2999-01-01"},
            {"reason": "unused reason", "decision": "d", "review_after": "2999-01-01"},
        ],
    )
    assert check_skips.main(["--table"]) == check_skips.EXIT_CLEAN
    out = capsys.readouterr().out
    assert "[unused]" in out
    assert "unused reason" in out


def test_table_treats_a_shadowed_prefix_as_unused(monkeypatch, capsys):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "set DXRP_LIVE=1")],
        [
            {"reason": "set DXRP", "prefix": True, "decision": "broad", "review_after": "2999-01-01"},
            {"reason": "set DXRP_LIVE=1", "decision": "precise", "review_after": "2999-01-01"},
        ],
    )
    assert check_skips.main(["--table"]) == check_skips.EXIT_CLEAN
    out = capsys.readouterr().out
    assert "[unused]" in out
    assert any(line.strip() == "set DXRP" for line in out.splitlines())


def test_table_marks_an_unused_entry_past_its_review_date(monkeypatch, capsys):
    _stub(
        monkeypatch,
        [],
        [{"reason": "unused stale", "decision": "d", "review_after": "2020-01-01"}],
    )
    assert check_skips.main(["--table"]) == check_skips.EXIT_CLEAN
    out = capsys.readouterr().out
    assert "unused stale" in out
    assert "PAST DUE" in out


def test_table_reports_unused_entries_even_when_there_are_no_skips(monkeypatch, capsys):
    _stub(
        monkeypatch,
        [],
        [{"reason": "unused reason", "decision": "d", "review_after": "2999-01-01"}],
    )
    assert check_skips.main(["--table"]) == check_skips.EXIT_CLEAN
    assert "[unused]" in capsys.readouterr().out


def test_table_never_fails_on_overdue(monkeypatch, capsys):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "a stale reason")],
        [{"reason": "a stale reason", "decision": "d", "review_after": "2020-01-01"}],
    )
    assert check_skips.main(["--table"]) == check_skips.EXIT_CLEAN
    assert "OVERDUE" in capsys.readouterr().out
