"""Parity checks between the published API docs and the generated catalog."""

from __future__ import annotations

import json
import subprocess
import sys
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "spec" / "tools.json"
OFFICIAL = ROOT / "spec" / "official_docs.json"


@cache
def _official() -> dict:
    return json.loads(OFFICIAL.read_text(encoding="utf-8"))


@cache
def _catalog_scopes() -> set[str]:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {
        tool["scope"]
        for group in catalog["groups"]
        for tool in group["tools"]
        if tool["scope"] not in (None, "")
    }


def test_every_catalog_scope_is_published() -> None:
    official = _official()
    missing = _catalog_scopes() - set(official["scopes"])
    assert not missing, f"catalog uses unpublished scopes: {sorted(missing)}"


def test_only_the_incognito_scope_is_published_but_unused() -> None:
    official = _official()
    assert set(official["scopes"]) - _catalog_scopes() == {"players.view_incognito"}, (
        "snapshot changed; update the parity test"
    )


def test_official_example_records_the_wrong_base_path() -> None:
    example = _official()["documented_examples"][0]
    assert example["method"] == "GET"
    assert example["path"] == "/api/v1/players", "snapshot changed; update this tripwire"
    assert example["path_is_wrong"] is True, "snapshot changed; update this tripwire"


def test_live_path_matches_the_documented_example() -> None:
    example = _official()["documented_examples"][0]
    if example["path"].startswith(example["wrong_base_prefix"] + "/"):
        expected_live = example["path"][len(example["wrong_base_prefix"]) :]
    else:
        expected_live = ""
    assert expected_live == example["live_path"], (
        "documented path and live_path disagree"
    )


def test_unknown_argument_is_rejected() -> None:
    result = subprocess.run(
        [sys.executable, "tools/build_official_coverage.py", "--chek"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 2
    assert "unknown argument" in result.stderr


def test_generated_coverage_docs_are_current() -> None:
    result = subprocess.run(
        [sys.executable, "tools/build_official_coverage.py", "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
