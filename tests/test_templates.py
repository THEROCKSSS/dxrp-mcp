"""The two hand-synced PR templates must keep the shared rules identical."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SHARED = [
    "- [ ] Behaviour change ships a test — or the PR says why it cannot",
    (
        "- [ ] New or changed skip has an entry in `tests/skip_allowlist.json` "
        "(`uv run python tools/check_skips.py` passes)"
    ),
]


def test_pr_templates_share_the_new_rules():
    for relative in (".forgejo/PULL_REQUEST_TEMPLATE.md", ".github/pull_request_template.md"):
        text = (ROOT / relative).read_text(encoding="utf-8")
        for line in SHARED:
            assert line in text, f"{relative} is missing: {line}"
