## What changed

<!-- One paragraph. Link the issue if there is one. -->

## Verification

- [ ] `uv run pytest`
- [ ] `uv run ruff check .`
- [ ] Behaviour change ships a test — or the PR says why it cannot
- [ ] New or changed skip has an entry in `tests/skip_allowlist.json` (`uv run python tools/check_skips.py` passes)
- [ ] `uv lock` when dependencies changed (`ci.yml` uses `uv sync --locked`)
- [ ] generated `--check` commands (if generated files changed)
- [ ] `uv run python tools/verify.py` is green locally
- [ ] Live smoke on TEST run after review (manual workflow) and its URL recorded
- [ ] wheel smoke (if packaging changed)

## Safety

- [ ] No API key, tenant UUID, player record or webhook URL in the diff or logs
- [ ] No write endpoint probed against production without authorization
- [ ] Existing tool names and read-only defaults preserved (or the change is called out)

## Notes for the reviewer

<!-- Known limitations, follow-ups, or a roadmap slice this belongs to. -->
