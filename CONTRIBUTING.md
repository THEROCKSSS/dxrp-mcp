# Contributing

## Setup

```bash
uv sync --locked
uv run pytest
uv run ruff check .
```

Python 3.10+ is required. The offline suite needs no credentials; live tests are
opt-in with `DXRP_LIVE=1`, `DXRP_API_KEY` and `DXRP_TENANT`.

## Generated files

Do not hand-edit `src/dxrp_client/operations.py`, `models.py`, `spec/tools.json`,
`spec/openapi.yaml`, `assets/*.svg`, `docs/map/index.html`, or the wheel data under
`src/dxrp_mcp/data/spec/`. Change the generator or the source spec, then run:

```bash
python tools/build_catalog.py
python tools/gen_client.py
python tools/sync_package_data.py
python tools/build_diagrams.py
python tools/build_svgs.py
python tools/build_map.py
```

Each has a `--check` form; CI runs all of them.

## Branches and PRs

- Work on a feature branch. `main` is PR-only and protected.
- Never push a key, a tenant uuid, a player record or a trace payload.
- Keep the PR scoped; generated-file churn belongs with the generator change.
- A PR needs a review verdict on its current head SHA and Owen's explicit go before
  merge. Do not self-merge.
- Forgejo is canonical. The public mirror is
  <https://github.com/THEROCKSSS/dxrp-mcp>; open issues and pull requests there
  for public contributions, or on the lab Forgejo for internal work.
- Before a release, all generated `--check` commands, ruff, pytest and the wheel
  smoke must pass.

## Tests

**A change that alters behaviour ships a test for that behaviour in the same pull request.** If it
genuinely cannot be tested — a docs-only edit, a version bump, a comment fix — say so in the PR.
"No test" with no reason is a review finding, not a judgement call.

Before you open or update a pull request, run the same gates locally:

```bash
uv run python tools/verify.py
```

It runs ruff, the offline suite, the skip gate, every generated `--check`, links and docs routes,
stops at the first failure, and prints the command that fixes it. `--list` shows the gates without
running them.

| Layer | Command | Needs a key |
|---|---|---|
| Offline | `uv run pytest` | no |
| Live | `uv run pytest -m live` | yes — [see below](#live-tests) |
| Wheel | `uv build`, install it in a clean venv, run `dxrp-mcp --list-tools` | no |

The wheel row installs into a clean venv rather than `uvx --from dist/*.whl`: PowerShell passes the
glob through literally, and on bash a raw wheel path does not let `uvx` infer the console-script
name. The concrete sequence:

```bash
rm -rf dist
uv build
uv venv /tmp/dxrp-wheel
uv pip install --python /tmp/dxrp-wheel/bin/python dist/*.whl
/tmp/dxrp-wheel/bin/dxrp-mcp --list-tools
```

On Windows, create the venv at `$env:TEMP\dxrp-wheel` and expand the glob yourself — PowerShell does
not expand it for a native command:

```powershell
Remove-Item -Recurse -Force dist -ErrorAction SilentlyContinue
uv build
uv venv $env:TEMP\dxrp-wheel
Get-ChildItem dist\*.whl | ForEach-Object { uv pip install --python $env:TEMP\dxrp-wheel\Scripts\python.exe $_.FullName }
& $env:TEMP\dxrp-wheel\Scripts\dxrp-mcp.exe --list-tools
```

The offline suite is what CI runs on every pull request, and it must pass with **no** environment
variables set. It covers the protocol handshakes (`initialize()` and `discover()`), the tool surface,
the generated client and the CLI. To run only the protocol handshakes:
`uv run pytest tests/test_protocols.py`.

#### Live tests

Live tests call the real API. They skip unless **all three** of `DXRP_LIVE=1`, `DXRP_API_KEY` and
`DXRP_TENANT` are set (the exact condition lives in `tests/_live.py`); with any one missing they skip
with a recorded reason rather than failing. A green `pytest -m live` with fewer than all three set is
not proof the live checks ran — every live test was skipped. They stay out of the default run because
they spend the key's shared budget of [10 requests per 10 seconds](docs/api/errors.md), so they run
before a release rather than on every push.

#### Live smoke on TEST (manual)

After the review verdict and before merge, a change that touches the server, catalog, transport,
tools or dependencies gets one manual run of the **live-smoke** workflow on the PR head. It uses only
the repo secrets `DXRP_TEST_API_KEY` and `DXRP_TEST_TENANT`, never production, and calls the public
read-only tools in `tools/live_smoke.py`. Record the run URL in the PR checkbox.

A DXRP key currently reports an empty `tenantPermissions` map, so the TEST smoke covers the 27 public
tools; scoped-tool coverage needs a key with permissions. Known TEST answers:
`/v1/public/ruleset` is `404` and `/v1/public/gamemode/default` is `403`.

#### When CI fails

| Failing step | Fix |
|---|---|
| Lint | `uv run ruff check --fix .`, then fix the rest by hand |
| Tests | `uv run pytest <file>::<test> -x -q` |
| Every skip is a decision | Add the reason to `tests/skip_allowlist.json`, or remove the skip; see [`docs/TESTING.md`](docs/TESTING.md) |
| Generated files are current | Run the named generator without `--check`, commit its output |
| Links / docs routes | Fix the path, or add the route to `spec/inventory.json` |

### Skips are decisions

A skipped test must be recorded in `tests/skip_allowlist.json` with the reason, why it is allowed and
a review date. `tools/check_skips.py` fails the build when a reason has no entry, and fails again when
an entry passes its review date. The policy behind those entries — including the two live-API
reasons — is written down in [`docs/TESTING.md`](docs/TESTING.md).

Never add a skip to silence a failure. Fix it, or record the decision.

### The merge gate

The `main` gate is the `ci / test (pull_request)` status check, with the rule set to apply to admins
too (`apply_to_admins`), so a red pull request cannot be merged by anyone including whoever wrote it.
Every PR also gets a **Mira verdict on its current head SHA**; there is no merge without one.

That lives in the repository's **branch-protection settings, not in a file.** The context string is
host-specific — Forgejo reports `ci / test (pull_request)` for a PR head — and if the workflow job is
renamed, it has to be updated there in the same change, or the gate silently stops matching anything.
Read the live value with `GET /api/v1/repos/<owner>/<repo>/branch_protections/main`.

## Style

- Ruff, line length 110, type hints on public functions.
- `from __future__ import annotations`.
- Errors to the model are `ToolError`; keep the problem+json `traceId`.
- Dark SVG house style: `#0f1420` ground, `#e6ebf5` ink, read `#3ddc84`,
  write `#ff8a1f`, monospace labels. Extend `tools/build_diagrams.py`.
- No prose in generated files, no secrets in any file.

## Good contributions

- Fix or extend the generated API reference and coverage report.
- Improve the MCP tool descriptions, prompts and client install docs.
- Add offline contract tests; live read-only tests are opt-in.
- Pick a roadmap slice from [`ROADMAP.md`](ROADMAP.md); v2 is the admin Discord
  bot, a separate project, so discuss scope before opening bot code here.
- Report a wrong endpoint, a stale probe result or a missing operation with the
  exact `operation_id`.

## Release

1. All `--check` commands clean; `ruff` and `pytest` green.
2. `uv build`; clean-venv install and `dxrp-mcp --list-tools`.
3. Bump `src/dxrp_mcp/_version.py`; update `CHANGELOG.md`, `server.json` and the
   pinned wheel/uvx references in `README.md` and `docs/install/*`.
4. Tag `vX.Y.Z`; attach wheel, sdist and `SHA256SUMS` to the Forgejo release.
5. Mirror the commit and tag to GitHub; create the GitHub release with the same
   assets and a short upgrade note.
6. PyPI and the MCP Registry publication requires Owen's approval; publish PyPI
   first, then the registry, because the registry verifies the PyPI README.
