"""The two hand-synced PR templates must keep the same checklist rules.

Adding a line to an exclusion set is a claim that the line is host-specific; justify it in review.
"""

from __future__ import annotations

import re
from collections import Counter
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
# `- [x]` is intentionally not matched: these templates ship unchecked, and a
# checked example line would otherwise be invisible to the drift check.
CHECKBOX = re.compile(r"[-*] \[ \]")


def _checkboxes(path: Path) -> set[str]:
    if not path.exists():
        pytest.fail(f"missing PR template: {path}")
    lines = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        stripped = raw.strip()
        if CHECKBOX.match(stripped):
            # Normalize the marker so `* [ ]` and `- [ ]` count as the same rule.
            lines.append(re.sub(r"^[-*]\s+", "- ", stripped))
    # A set would hide a duplicated rule; duplicates are a template bug.
    duplicates = sorted(line for line, count in Counter(lines).items() if count > 1)
    if duplicates:
        pytest.fail(f"duplicate checklist line(s) in {path}: {duplicates}")
    return set(lines)


@pytest.fixture(scope="module")
def checkboxes() -> tuple[set[str], set[str]]:
    return _checkboxes(FORGEJO), _checkboxes(GITHUB)


def test_exclusion_sets_have_no_stale_entries(checkboxes):
    forgejo, github = checkboxes
    assert FORGEJO_ONLY <= forgejo
    assert GITHUB_ONLY <= github


def test_exclusion_sets_do_not_overlap():
    assert not (FORGEJO_ONLY & GITHUB_ONLY)


def test_pr_templates_share_the_same_rules(checkboxes):
    forgejo, github = checkboxes
    shared_forgejo = forgejo - FORGEJO_ONLY
    shared_github = github - GITHUB_ONLY
    assert shared_forgejo == shared_github, (
        "PR templates drifted. Forgejo-only: "
        f"{sorted(shared_forgejo - shared_github)}; GitHub-only: "
        f"{sorted(shared_github - shared_forgejo)}"
    )
