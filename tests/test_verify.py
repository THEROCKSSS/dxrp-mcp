"""Offline checks for the one-command local gate."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("verify", ROOT / "tools" / "verify.py")
assert SPEC is not None
assert SPEC.loader is not None
verify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify)


def test_every_gate_has_a_unique_name_and_a_fix_hint():
    steps = verify.build_steps(Path("report.xml"))
    assert steps
    names = [name for name, _, _ in steps]
    assert len(names) == len(set(names)), "duplicate gate name"
    for name, command, hint in steps:
        assert command, f"{name} has no command"
        assert hint.strip(), f"{name} has no fix hint"


def test_skip_gate_reads_the_same_pytest_report():
    report = Path("some-report.xml")
    steps = {name: command for name, command, _ in verify.build_steps(report)}
    assert str(report) in steps["skip gate"]
    assert str(report) in steps["pytest"]


def test_list_mode_prints_the_gates_without_running_them(capsys):
    assert verify.main(["--list"]) == 0
    out = capsys.readouterr().out
    assert "ruff" in out
    assert "skip gate" in out
    assert "docs routes" in out
