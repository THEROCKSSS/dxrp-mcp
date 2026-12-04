"""Parity checks between the published API docs and the generated catalog."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "spec" / "tools.json"
OFFICIAL = ROOT / "spec" / "official_docs.json"


def _catalog_scopes() -> set[str]:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {
        tool["scope"]
        for group in catalog["groups"]
        for tool in group["tools"]
        if tool["scope"] not in (None, "")
    }


def test_every_catalog_scope_is_published() -> None:
    official = json.loads(OFFICIAL.read_text(encoding="utf-8"))
    assert _catalog_scopes() <= set(official["scopes"])


def test_only_the_incognito_scope_is_published_but_unused() -> None:
    official = json.loads(OFFICIAL.read_text(encoding="utf-8"))
    assert set(official["scopes"]) - _catalog_scopes() == {"players.view_incognito"}


def test_official_example_records_the_wrong_base_path() -> None:
    official = json.loads(OFFICIAL.read_text(encoding="utf-8"))
    example = official["documented_examples"][0]
    assert example["method"] == "GET"
    assert example["path"] == "/api/v1/players"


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
