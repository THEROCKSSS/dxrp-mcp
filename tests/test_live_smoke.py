"""Offline checks for the manual TEST smoke script."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("live_smoke", ROOT / "tools" / "live_smoke.py")
assert SPEC is not None
assert SPEC.loader is not None
live_smoke = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(live_smoke)


def _catalog() -> dict[str, dict]:
    data = json.loads((ROOT / "spec" / "tools.json").read_text(encoding="utf-8"))
    return {tool["name"]: tool for group in data["groups"] for tool in group["tools"]}


def test_smoke_only_uses_public_reads():
    catalog = _catalog()
    for name, _ in live_smoke.TOOLS:
        assert name in catalog, f"{name} is not in the catalog"
        tool = catalog[name]
        assert tool["access"] == "read", f"{name} must be a read tool"
        assert tool["verb"] == "GET", f"{name} must be a GET"
        assert tool.get("scope") == "", f"{name} must be public (scope '')"
        assert not tool.get("session_only"), f"{name} must not need a portal session"


def test_smoke_refuses_without_the_manual_guards(monkeypatch):
    for name in live_smoke.GUARD_VARS:
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(SystemExit, match="DXRP_SMOKE_NETWORK"):
        live_smoke._guard()


def test_smoke_refuses_a_non_test_network(monkeypatch):
    for name in live_smoke.GUARD_VARS:
        monkeypatch.setenv(name, "set")
    monkeypatch.setenv("DXRP_SMOKE_NETWORK", "production")
    with pytest.raises(SystemExit, match="must be 'test'"):
        live_smoke._guard()


def test_smoke_accepts_an_explicit_test_network(monkeypatch):
    for name in live_smoke.GUARD_VARS:
        monkeypatch.setenv(name, "set")
    monkeypatch.setenv("DXRP_SMOKE_NETWORK", "TEST")
    live_smoke._guard()


def test_summary_never_dumps_a_payload():
    assert live_smoke._summarise('["a", "b"]') == "list of 2"
    assert live_smoke._summarise('{"items": [1, 2], "totalCount": 9}') == "page of 2 (total 9)"
    assert live_smoke._summarise('{"count": 4, "name": "x"}') == "object with keys: count, name"
    assert live_smoke._summarise("plain text") == "plain text"
