"""Unit tests for tools/check_skips.py.

The tool itself was proved by hand when it was written; these keep that proof. They
cover the parsing, the strict-by-default matching, the allowlist contract and the
overdue rule — the four places a future edit is most likely to loosen a gate that
nobody notices got looser.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import _live
import pytest

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("check_skips", ROOT / "tools" / "check_skips.py")
assert SPEC and SPEC.loader
check_skips = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_skips)


def test_skip_line_parses_the_real_pytest_format():
    line = "SKIPPED [74] tests/test_contract.py:167: set DXRP_LIVE=1 and DXRP_API_KEY/DXRP_TENANT"
    match = check_skips.SKIP_LINE.match(line)
    assert match, line
    assert match.group(1) == "74"
    assert match.group("where") == "tests/test_contract.py:167"
    assert match.group("reason") == "set DXRP_LIVE=1 and DXRP_API_KEY/DXRP_TENANT"


def test_skip_line_handles_backslash_paths():
    line = "SKIPPED [1] tests\\test_mcp_server.py:203: set DXRP_LIVE=1"
    match = check_skips.SKIP_LINE.match(line)
    assert match
    assert match.group("where") == "tests\\test_mcp_server.py:203"


def test_skip_line_ignores_unrelated_output():
    assert check_skips.SKIP_LINE.match("45 passed, 76 skipped in 9.73s") is None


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
    except SystemExit as exc:
        # load_allowlist raises SystemExit; letting it escape would abort the whole
        # session instead of reporting this as the single failing test.
        pytest.fail(f"the committed allowlist is invalid: {exc}")
    assert entries, "the allowlist must decide something"
    for entry in entries:
        assert entry["reason"].strip()
        assert entry["decision"].strip()
        dt.date.fromisoformat(entry["review_after"])


def test_missing_allowed_key_is_a_clean_error(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text('{"allowed_typo": []}', encoding="utf-8")
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(SystemExit, match="no top-level"):
        check_skips.load_allowlist()


def test_invalid_json_is_a_clean_error(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text("{not json", encoding="utf-8")
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(SystemExit, match="not valid JSON"):
        check_skips.load_allowlist()


def test_bad_review_date_is_a_clean_error(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text(
        '{"allowed": [{"reason": "r", "decision": "d", "review_after": "soon"}]}',
        encoding="utf-8",
    )
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(SystemExit, match="not an ISO date"):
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
    with pytest.raises(SystemExit, match="must be true or false"):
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
    with pytest.raises(SystemExit, match="duplicate allowlist reason"):
        check_skips.load_allowlist()


# ---------------------------------------------------------------- exit codes


def _stub(monkeypatch, rows, entries):
    monkeypatch.setattr(check_skips, "collect_skips", lambda: rows)
    monkeypatch.setattr(check_skips, "load_allowlist", lambda: entries)


def test_main_returns_zero_when_the_decision_is_current(monkeypatch):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "a decided reason")],
        [{"reason": "a decided reason", "decision": "d", "review_after": "2999-01-01"}],
    )
    assert check_skips.main() == check_skips.EXIT_CLEAN


def test_main_returns_one_for_an_undecided_reason(monkeypatch):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "nobody decided this")],
        [{"reason": "a decided reason", "decision": "d", "review_after": "2999-01-01"}],
    )
    assert check_skips.main() == check_skips.EXIT_UNDECIDED


def test_main_returns_one_when_a_decision_is_overdue(monkeypatch):
    _stub(
        monkeypatch,
        [(1, "tests/test_x.py:1", "a stale reason")],
        [{"reason": "a stale reason", "decision": "d", "review_after": "2020-01-01"}],
    )
    assert check_skips.main() == check_skips.EXIT_UNDECIDED


def test_main_returns_two_when_the_suite_cannot_be_measured(monkeypatch):
    def boom():
        raise check_skips.Unmeasurable("pytest would not start")

    monkeypatch.setattr(check_skips, "collect_skips", boom)
    assert check_skips.main() == check_skips.EXIT_UNMEASURABLE


def test_clean_env_scrubs_the_live_switch(monkeypatch):
    monkeypatch.setenv("DXRP_LIVE", "1")
    monkeypatch.setenv("DXRP_API_KEY", "placeholder")
    env = check_skips._clean_env()
    # The gate must never run the live suite: it would hit production and report no skips.
    assert "DXRP_LIVE" not in env
    assert env.get("DXRP_API_KEY") == "placeholder"


# ---------------------------------------------------------------- drift guards


def test_live_reason_constants_are_in_the_allowlist():
    """The reason strings live in tests/_live.py; the allowlist must agree byte for byte."""
    entries = {entry["reason"] for entry in check_skips.load_allowlist()}
    assert _live.LIVE_REASON in entries
    assert _live.LIVE_CALL_REASON in entries


# ---------------------------------------------------------------- collect_skips


def _fake_run(monkeypatch, stdout, returncode=0):
    seen: dict = {}

    def fake(*args, **kwargs):
        seen.update(kwargs)
        seen["_args"] = args
        return SimpleNamespace(stdout=stdout, stderr="", returncode=returncode)

    monkeypatch.setattr(check_skips.subprocess, "run", fake)
    return seen


def test_collect_skips_forces_the_live_switch_off(monkeypatch):
    """Pins the call site, not just _clean_env — deleting env= must fail here."""
    monkeypatch.setenv("DXRP_LIVE", "1")
    monkeypatch.setenv("PYTEST_ADDOPTS", "--co")
    monkeypatch.setenv("PYTEST_PLUGINS", "something")
    seen = _fake_run(monkeypatch, "62 passed, 0 skipped in 9.5s\n")

    check_skips.collect_skips()

    assert "DXRP_LIVE" not in seen["env"]
    assert "PYTEST_ADDOPTS" not in seen["env"]
    assert "PYTEST_PLUGINS" not in seen["env"]
    assert seen["encoding"] == "utf-8"
    assert "--color=no" in seen["_args"][0]


def test_collect_skips_raises_when_skipped_lines_do_not_parse(monkeypatch):
    _fake_run(monkeypatch, "SKIPPED [1] a-shape-this-parser-cannot-read\n76 skipped in 9s\n")
    with pytest.raises(check_skips.Unmeasurable, match="none of them parsed"):
        check_skips.collect_skips()


def test_collect_skips_rejects_a_summary_that_disagrees(monkeypatch):
    _fake_run(monkeypatch, "SKIPPED [1] tests/test_x.py:1: a reason\n1 passed, 5 skipped in 1s\n")
    with pytest.raises(check_skips.Unmeasurable, match="summary reports 5"):
        check_skips.collect_skips()


def test_collect_skips_rejects_output_with_no_run_summary(monkeypatch):
    # What `--co` prints: nothing ran, so nothing may be concluded.
    _fake_run(monkeypatch, "76 tests collected in 0.20s\n")
    with pytest.raises(check_skips.Unmeasurable, match="no run summary"):
        check_skips.collect_skips()


def test_collect_skips_returns_rows_and_warns_on_a_red_inner_run(monkeypatch, capsys):
    _fake_run(
        monkeypatch,
        "SKIPPED [1] tests/test_x.py:1: a reason\n1 failed, 1 skipped in 1s\n",
        returncode=1,
    )
    rows = check_skips.collect_skips()
    assert rows == [(1, "tests/test_x.py:1", "a reason")]
    assert "warning" in capsys.readouterr().err


def test_summary_counts_ignore_numbers_inside_a_skip_reason(monkeypatch):
    """A reason containing "5 skipped" must not impersonate pytest's summary line."""
    _fake_run(
        monkeypatch,
        "SKIPPED [1] tests/test_x.py:1: flaky after 5 skipped runs\n"
        "1 passed, 1 skipped in 1s\n",
    )
    rows = check_skips.collect_skips()
    assert rows == [(1, "tests/test_x.py:1", "flaky after 5 skipped runs")]


def test_summary_line_ignores_a_plugin_writing_after_the_summary():
    stdout = (
        "SKIPPED [1] tests/test_x.py:1: a reason\n"
        "1 passed, 1 skipped in 1s\n"
        "TOTAL coverage 87%\n"
    )
    assert check_skips._summary_line(stdout) == "1 passed, 1 skipped in 1s"


def test_summary_line_ignores_a_post_summary_line_with_a_duration():
    stdout = (
        "SKIPPED [1] tests/test_x.py:1: a reason\n"
        "1 passed, 1 skipped in 1s\n"
        "plugin in 5.2s\n"
    )
    assert check_skips._summary_line(stdout) == "1 passed, 1 skipped in 1s"


def test_collect_skips_still_cross_checks_after_a_plugin_writes(monkeypatch):
    _fake_run(
        monkeypatch,
        "SKIPPED [1] tests/test_x.py:1: a reason\n"
        "1 passed, 5 skipped in 1s\n"
        "TOTAL coverage 87%\n",
    )
    with pytest.raises(check_skips.Unmeasurable, match="summary reports 5"):
        check_skips.collect_skips()


def test_summary_line_matches_a_long_run():
    # pytest 9.2 emits "<n>s (<h:mm:ss>)" past a minute; accept a clock-only form too
    # so a future format change cannot disable the cross-check.
    for stdout in (
        "72 passed, 76 skipped in 75.32s (0:01:15)",
        "72 passed, 76 skipped in 1:15.32",
    ):
        assert check_skips._summary_line(stdout) == stdout


def test_collect_skips_rejects_a_red_run_with_no_skips(monkeypatch):
    _fake_run(monkeypatch, "1 failed in 1s\n", returncode=1)
    with pytest.raises(check_skips.Unmeasurable, match="reported no skips"):
        check_skips.collect_skips()


def test_main_validates_the_allowlist_before_running_the_suite(monkeypatch):
    order: list[str] = []

    def load():
        order.append("allowlist")
        return []

    def collect():
        order.append("suite")
        return []

    monkeypatch.setattr(check_skips, "load_allowlist", load)
    monkeypatch.setattr(check_skips, "collect_skips", collect)
    assert check_skips.main() == check_skips.EXIT_CLEAN
    assert order == ["allowlist", "suite"]


def test_skip_line_parses_a_path_with_spaces():
    line = "SKIPPED [2] C:\\Users\\John Doe\\repo\\tests\\test_x.py:12: some reason"
    match = check_skips.SKIP_LINE.match(line)
    assert match, line
    assert match.group("where") == "C:\\Users\\John Doe\\repo\\tests\\test_x.py:12"
    assert match.group("reason") == "some reason"


def test_exact_match_beats_a_prefix_listed_first():
    entries = [
        {"reason": "set DXRP", "prefix": True, "decision": "broad", "review_after": "2999-01-01"},
        {"reason": "set DXRP_LIVE=1", "decision": "precise", "review_after": "2999-01-01"},
    ]
    chosen = check_skips.entry_for("set DXRP_LIVE=1", entries)
    assert chosen is not None and chosen["decision"] == "precise"
