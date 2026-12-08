"""The two hand-synced PR templates must keep the same checklist rules."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FORGEJO = ROOT / ".forgejo" / "PULL_REQUEST_TEMPLATE.md"
GITHUB = ROOT / ".github" / "pull_request_template.md"

# Lines that legitimately differ because the hosts expose different features.
# Every other checklist line must appear in both files; a new line on one side
# fails this test until it is either mirrored or added to a set here.
FORGEJO_ONLY = {
    "- [ ] Every generated-file `--check` is clean",
    "- [ ] `uv build` and the wheel smoke pass (if packaging changed)",
    "- [ ] Live protocol check with the SDK client (if server/protocol changed)",
    "- [ ] No key, tenant uuid, player record or trace payload in the diff, tests or screenshots.",
    "- [ ] No write endpoint was probed against production.",
    "- [ ] Writes remain opt-in and confirm-gated (if the tool surface changed).",
    "- [ ] Mira (or a human reviewer) has a verdict on the current head SHA.",
    "- [ ] Every finding is fixed, or dismissed with a reason.",
}
GITHUB_ONLY = {
    "- [ ] `uv lock` when dependencies changed (`ci.yml` uses `uv sync --locked`)",
    "- [ ] generated `--check` commands (if generated files changed)",
    "- [ ] wheel smoke (if packaging changed)",
    "- [ ] No API key, tenant UUID, player record or webhook URL in the diff or logs",
    "- [ ] No write endpoint probed against production without authorization",
    "- [ ] Existing tool names and read-only defaults preserved (or the change is called out)",
}
CHECKBOX = re.compile(r"[-*] \[ \]")


def _checkboxes(path: Path) -> set[str]:
    if not path.exists():
        pytest.fail(f"missing PR template: {path}")
    lines = [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if CHECKBOX.match(line.strip())
    ]
    # A set would hide a duplicated rule; duplicates are a template bug.
    duplicates = sorted({line for line in lines if lines.count(line) > 1})
    assert not duplicates, f"duplicate checklist line(s) in {path}: {duplicates}"
    return set(lines)


def test_exclusion_sets_have_no_stale_entries():
    assert FORGEJO_ONLY <= _checkboxes(FORGEJO)
    assert GITHUB_ONLY <= _checkboxes(GITHUB)


def test_pr_templates_share_the_same_rules():
    shared_forgejo = _checkboxes(FORGEJO) - FORGEJO_ONLY
    shared_github = _checkboxes(GITHUB) - GITHUB_ONLY
    assert shared_forgejo == shared_github, (
        "PR templates drifted. Forgejo-only: "
        f"{sorted(shared_forgejo - shared_github)}; GitHub-only: "
        f"{sorted(shared_github - shared_forgejo)}"
    )
