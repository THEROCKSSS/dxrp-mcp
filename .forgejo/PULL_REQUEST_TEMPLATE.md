## What

## Why

## Checks

- [ ] `uv run ruff check .`
- [ ] `uv run pytest`
- [ ] Behaviour change ships a test — or the PR says why it cannot
- [ ] New or changed skip has an entry in `tests/skip_allowlist.json` (`uv run python tools/check_skips.py` passes)
- [ ] Every generated-file `--check` is clean
- [ ] `uv build` and the wheel smoke pass (if packaging changed)
- [ ] `uv run python tools/verify.py` is green locally
- [ ] Live smoke on TEST run after review (manual workflow) and its URL recorded
- [ ] Live protocol check with the SDK client (if server/protocol changed)

## Safety

- [ ] No key, tenant uuid, player record or trace payload in the diff, tests or screenshots.
- [ ] No write endpoint was probed against production.
- [ ] Writes remain opt-in and confirm-gated (if the tool surface changed).

## Review

- [ ] Mira (or a human reviewer) has a verdict on the current head SHA.
- [ ] Every finding is fixed, or dismissed with a reason.
