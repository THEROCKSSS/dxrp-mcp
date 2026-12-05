"""Unit tests for tools/check_skips.py.

The tool itself was proved by hand when it was written; these keep that proof. They
cover the parsing, the strict-by-default matching, the allowlist contract and the
overdue rule — the four places a future edit is most likely to loosen a gate that
nobody notices got looser.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
from pathlib import Path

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
    entries = check_skips.load_allowlist()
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


def test_bad_review_date_is_a_clean_error(tmp_path, monkeypatch):
    broken = tmp_path / "skip_allowlist.json"
    broken.write_text(
        '{"allowed": [{"reason": "r", "decision": "d", "review_after": "soon"}]}',
        encoding="utf-8",
    )
    monkeypatch.setattr(check_skips, "ALLOWLIST", broken)
    with pytest.raises(SystemExit, match="not an ISO date"):
        check_skips.load_allowlist()
