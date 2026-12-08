<!-- GENERATED FROM AGENTS.md BY tools/build_agent_docs.py — DO NOT EDIT. -->
<!-- Edit AGENTS.md, then run: python tools/build_agent_docs.py -->

# AGENTS.md — the canonical guide for agents working in this repo

This repository turns the DXRP network API into an MCP server: **one MCP tool per API
operation**, generated from a checked-in catalog. Humans start at `README.md`; agents
start here.

`CLAUDE.md` is generated from this file by `tools/build_agent_docs.py`. Edit
`AGENTS.md`, then run the generator. CI fails when the two drift.

## What this is

- `dxrp-mcp` — an MCP server (stdio and Streamable HTTP) and a typed Python client for
  `https://api.dxrp.net/v1`.
- 333 operations: 154 read, 179 write, 39 `session_only` (portal-cookie only).
- Read-only by default: **115** read tools for a typical key. `--allow-writes` exposes
  279; the full 333 needs both opt-ins. 74 operations are live-verified.
- Writes are hidden until `--allow-writes`, and every write requires `confirm=true`;
  `dry_run=true` previews the request.
- Protocol 2026-07-28 (`server/discover`) plus the `initialize` handshake for
  2025-11-25 / 2025-06-18 / 2024-11-05 clients.
- One version source: `src/dxrp_mcp/_version.py` (currently 0.2.0).
- A one-command local gate (`tools/verify.py`) mirrors CI, and a manual
  TEST-tenant smoke (`tools/live_smoke.py`) proves the public tool surface
  after review. Neither uses production credentials.

## Quickstart

```bash
uv sync --locked
uv run pytest
uv run python -m dxrp_mcp --list-tools            # 115 read-only tools, no credentials
uv run python -m dxrp_mcp --doctor                # needs DXRP_API_KEY + DXRP_TENANT
uv run python -m dxrp_mcp --allow-writes           # write tools, still confirm-gated
uv run python -m dxrp_mcp --transport http        # 127.0.0.1:8765/mcp
```

`DXRP_TENANT` is the UUID prefix of `roles[0]` from `GET /v1/identity/me`. It is not
interchangeable with the key's display name. Never commit either value.

## Repository map

| Path | What it is |
|---|---|
| `src/dxrp_mcp/server.py` | SDK-based MCP server: `Runtime`, catalog tools, resources, prompts, `doctor` |
| `src/dxrp_mcp/catalog.py` | Loads the catalog, scope/session/write gating, JSON Schema per tool |
| `src/dxrp_mcp/__main__.py` | CLI: transport, toolsets, `--list-tools`, `--doctor` |
| `src/dxrp_mcp/_paths.py` | Chooses repo `spec/` in a checkout, package data in a wheel |
| `src/dxrp_mcp/_version.py` | The only version literal |
| `src/dxrp_mcp/data/spec/` | Wheel copy of the runtime catalog (generated) |
| `src/dxrp_client/_http.py` | Transport: rate limiter, GET-only retry, HTTPS-only, no redirects |
| `src/dxrp_client/operations.py` | Generated functions, one per operation (do not edit) |
| `src/dxrp_client/models.py` | Generated DTOs from the OpenAPI document (do not edit) |
| `src/dxrp_client/ping.py` | Small read-only smoke CLI |
| `spec/tools.json` | Source of truth: groups, tool names, verb, path, access, scope, session_only |
| `spec/inventory.json` | Operations and parameters extracted from the portal |
| `spec/client_map.json` | Operation id → generated client function |
| `spec/openapi.yaml` | OpenAPI 3.1 document served as `dxrp://openapi` |
| `spec/probes.json` | Recorded live probe results (read-only probes only) |
| `tools/gen_client.py` | Generates `operations.py`, `models.py`, `client_map.json`; `--check` |
| `tools/build_catalog.py` | Generates `spec/tools.json` from the inventory |
| `tools/build_svgs.py` | Banner/tool SVGs; `--check` |
| `tools/build_diagrams.py` | Endpoint map/index, architecture, lifecycle, protocol matrix; `--check` |
| `tools/build_map.py` | Searchable HTML tool map at `docs/map/index.html`; `--check` |
| `tools/build_agent_docs.py` | Generates `CLAUDE.md` from this file; `--check` |
| `tools/sync_package_data.py` | Copies the runtime catalog into the package; `--check` |
| `tools/check_links.py` | Verifies relative links in README and `docs/**` |
| `tools/verify.py` | One-command local gate: ruff, pytest, skip gate, generated checks, links, docs routes |
| `tools/live_smoke.py` | Manual TEST-tenant smoke of the public MCP tool surface (`DXRP_SMOKE_NETWORK=test` guard) |
| `tests/test_live_smoke.py`, `tests/test_verify.py` | Offline guards for the manual smoke and the local gate |
| `docs/ecosystem.md` | Official `dxura/dxrp` docs/SDK/skill map, what we adopted, and known discrepancies |
| `tools/release_checksums.py` | Writes/verifies `dist/SHA256SUMS` |
| `tools/probe_api.py` | Read-only API prober (needs key + tenant, browser UA/Origin) |
| `tools/extract_from_portal.py` | Portal extractor (session cookie; not for normal work) |
| `tools/build_docs.py`, `tools/check_docs.py` | API docs generator and route/link checks |
| `tests/test_contract.py` | Catalog/client contract and live read-only tests (`DXRP_LIVE=1`) |
| `tests/test_mcp_server.py` | SDK server: gating, write guard, dry-run, resources, CLI |
| `tests/test_protocols.py` | In-process SDK: `initialize` 2025-11-25 and `discover` 2026-07-28 |
| `tests/test_manifest.py` | `server.json` name/version/env/transport vs `_version.py` |
| `tests/test_plugin.py` | Hermes Agent Plugins package schema/launch/env contract |
| `tests/test_budget.py` | Read-only listing budget (< 120 kB; currently ~49 kB) |
| `tests/test_rate_limit.py` | Process-wide token bucket under parallel callers |
| `tests/test_doctor.py` | Identity-200/tenant-403 diagnosis and success path |
| `docs/api/` | API reference, scopes and provenance |
| `docs/plan/` | Design docs (server, Discord bot) |
| `docs/tools/index.html` | Browsable tool index |
| `docs/map/index.html` | Searchable 333-tool map (generated) |
| `docs/install/` | Generic, Claude Desktop, Codex, Hermes, VS Code, Cursor |
| `docs/integrations/dxrp.md` | Community-tool note, DXRP verification steps, outreach draft |
| `docs/operations/ci-runner.md` | Self-hosted Forgejo runner runbook (VM100) |
| `integrations/hermes/` | Agent Plugins v1 package (`plugin.json`, `mcp.json`) |
| `assets/` | Generated SVGs (banner, endpoint map/index, architecture, lifecycle, protocol matrix) |
| `.forgejo/workflows/ci.yaml` | CI: lint, tests, drift checks, wheel build, clean-venv smoke |
| `.forgejo/ISSUE_TEMPLATE/`, `.forgejo/PULL_REQUEST_TEMPLATE.md` | Contribution templates |
| `pyproject.toml` | Hatchling build, entry point, deps, pytest/ruff config |
| `server.json` | MCP Registry manifest (PyPI, stdio, env vars) |
| `ARCHITECTURE.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md` | Project docs |
| `CODE_OF_CONDUCT.md` | Contributor Covenant 2.1 |
| `HANDOFF.md` | Current state, traps, release checklist |
| `README.md`, `ROADMAP.md` | Human entry point and phase plan |

## Where to change X

| Task | Change |
|---|---|
| Add or rename a tool | `spec/tools.json` (via `tools/build_catalog.py`); regenerate the client map if needed |
| Change a tool's parameters | `spec/inventory.json`, then `python tools/gen_client.py` and `python tools/build_catalog.py` |
| Change the write guard | `src/dxrp_mcp/server.py` (`Runtime.invoke`) and `src/dxrp_client/_http.py` |
| Change scope gating | `src/dxrp_mcp/catalog.py` (`Catalog.visible`, `input_schema`) |
| Change the protocol/transport | `src/dxrp_mcp/server.py` (`build_server`, `serve`) |
| Add a resource or prompt | `src/dxrp_mcp/server.py` (`Runtime.read_resource`, `Runtime.prompt`, `build_server`) |
| Change packaging/data path | `pyproject.toml`, `src/dxrp_mcp/_paths.py`, `tools/sync_package_data.py` |
| Change diagrams or the map | `tools/build_diagrams.py`, `tools/build_map.py`, then regenerate |
| Change agent docs | `AGENTS.md`, then `python tools/build_agent_docs.py` |
| Change the Hermes package | `integrations/hermes/*.json`, then `hermes plugins validate integrations/hermes` |
| Change CI or the runner | `.forgejo/workflows/ci.yaml`, `docs/operations/ci-runner.md` |
| Change the local gate | `tools/verify.py`; keep its steps matched to `.forgejo/workflows/ci.yaml` |
| Change the TEST smoke | `tools/live_smoke.py`, `tests/test_live_smoke.py`, both `live-smoke` workflows |
| Change the contributor contract | `CONTRIBUTING.md`, both PR templates, `docs/TESTING.md` |

## Generation pipeline

Everything generated is deterministic and checked in. Never hand-edit generated output.

```bash
python tools/gen_client.py            # operations.py, models.py, client_map.json
python tools/gen_client.py --check
python tools/build_catalog.py         # spec/tools.json
python tools/build_svgs.py            # banner + tool SVGs
python tools/build_svgs.py --check
python tools/build_diagrams.py        # endpoint map/index + architecture/lifecycle/matrix
python tools/build_diagrams.py --check
python tools/build_map.py             # docs/map/index.html
python tools/build_map.py --check
python tools/sync_package_data.py     # wheel data
python tools/sync_package_data.py --check
python tools/build_agent_docs.py      # CLAUDE.md from AGENTS.md
python tools/build_agent_docs.py --check
python tools/check_links.py           # relative links in docs
```

Order matters when the catalog changes: `build_catalog.py` → `gen_client.py` →
`sync_package_data.py` → `build_diagrams.py` → `build_map.py` → `build_svgs.py` → tests.

## Testing layers

1. **Offline** (default, CI): catalog integrity, scope gating, write guard, dry-run,
   resources, prompts, CLI, protocol matrix, manifest/plugin drift, listing budget,
   rate limiter, doctor, generated-file checks, links. No key required.
2. **Live read-only** (`DXRP_LIVE=1` + `DXRP_API_KEY` + `DXRP_TENANT`): a real
   `players_get_all` call and the OpenAPI resource. Never writes.
3. **Transport**: an SDK client over stdio and Streamable HTTP. The 2026-07-28 path is
   exercised with `session.discover()`; the handshake path with `initialize()`.
4. **Manual TEST smoke** (`workflow_dispatch` only): `tools/live_smoke.py` against
   the TEST tenant. It checks the key/tenant pair and calls five public read-only
   tools. It is not part of PR/push CI and must never use production credentials.

```bash
uv run pytest
DXRP_LIVE=1 uv run pytest tests/test_mcp_server.py -k live
```

## Verify before you push

Run the same gates CI runs, in order, with a fix hint on the first failure:

```bash
uv run python tools/verify.py          # ruff, pytest, skip gate, all --check, links, docs
uv run python tools/verify.py --list   # show the gates without running them
```

CI runs the same steps in `.forgejo/workflows/ci.yaml` (and the GitHub mirror). If
`verify.py` is green locally, a red CI run is a runner/environment problem, not a
code problem.

## Live smoke on TEST (manual, after review)

When a change touches the server, catalog, transport, tools or dependencies, run the
manual smoke **after the review verdict and before merge**:

1. Actions → **live-smoke** → **Run workflow** on the PR head (Forgejo). GitHub's
   button appears once this workflow is on the default branch.
2. It reads only the repo secrets `DXRP_TEST_API_KEY` and `DXRP_TEST_TENANT`. It
   never reads production secrets and only calls public GET tools.
3. Paste the run URL into the PR; the template has a checkbox for it.
4. The final step prints the fix checklist on failure.

A DXRP API key's `tenantPermissions` map currently comes back empty, so the server
exposes the 27 public tools and hides every scoped one. The smoke asserts that
public surface and reports the trap; scoped coverage needs a key whose permissions
map is populated. On the TEST tenant `/v1/public/ruleset` answers `404` and
`/v1/public/gamemode/default` answers `403`, so neither is in the smoke.

## Invariants (do not break)

- **Read-only default.** No write tool in the surface unless `--allow-writes`.
- **Confirm gate.** Every write needs `confirm=true`. `dry_run=true` must never send.
- **Fail closed.** No credentials → exit 2. No `tenantPermissions` → refuse to list.
  A tool the key cannot use is not listed.
- **Session-only tools stay hidden** unless `--include-session-only` is explicit.
- **No secrets in the repo.** No key, tenant uuid, player record, trace payload,
  screenshot or test fixture.
- **Generated files stay generated.** Every `--check` above must pass.
- **The TEST smoke never touches production.** `workflow_dispatch` only,
  `DXRP_TEST_*` secrets only, public GET tools only.
- **HTTPS only, no redirects.** The API key must never leave `api.dxrp.net`.
- **Rate limit is 10 requests / 10 s per key.** Retries only for idempotent GETs.
- **The Hermes package launches an installed console script**, never a live PyPI
  download. Install is an explicit user action.

## Known traps

- Base path is **`/v1`**, not `/api/v1`. The public docs are wrong.
- Cloudflare answers `403 error_code 1010` to non-browser user agents; send a browser
  `User-Agent` and `Origin: https://dxrp.net`.
- A wrong tenant still gets `200` on `identity/me` and `403`s tenant-scoped routes.
  `doctor` performs a tenant-scoped read to catch this.
- The TEST key's `tenantPermissions` is empty, so a read-only server exposes **27
  public tools** and hides every scoped one. On TEST, `/v1/public/ruleset` answers
  `404` and `/v1/public/gamemode/default` answers `403`; use `tools/live_smoke.py`,
  not the full live contract suite, for the manual TEST pass.
- The full 333-tool listing is ~191 kB; the read-only default is ~49 kB. Use
  `--toolsets` for a narrower surface.
- `GET /v1/dashboard/player` answers `500` upstream; check upstream before debugging.
- A wheel needs package data; use `_paths.SPEC`, not a repo-relative path.
- Forgejo merge API can answer `200` with an empty body, and a just-pushed PR may need
  a few seconds before `mergeable` is true; read the PR and `main` back.
- Rootless Podman runner: default bridge cannot reach the host's published Forgejo
  port; use host networking + `127.0.0.1`, and a systemd user unit + linger for reboot
  persistence. See `docs/operations/ci-runner.md`.
- Windows checkout + native tools: pass `C:/...` forward-slash paths; console scripts
  live under `.venv/Scripts`.

## Release checklist

1. `uv run python tools/verify.py`; every gate is green (it runs `uv sync`-installed
   ruff, pytest, the skip gate, every generated `--check`, links and docs routes).
2. Every `--check` above is clean; `tools/check_links.py` is clean.
3. `uv build`; install the wheel in a clean venv and run `dxrp-mcp --list-tools`;
   `tools/release_checksums.py`.
4. Run the manual **live-smoke** workflow on the TEST tenant and record the run URL;
   then `uv run python -m dxrp_mcp --doctor` with the real key (no secret output).
5. `mcp-publisher validate server.json`.
6. Update `CHANGELOG.md`; bump `_version.py`, `server.json` and pinned install docs;
   regenerate package data and `CLAUDE.md`.
7. Tag `vX.Y.Z`; attach wheel, sdist and `SHA256SUMS` to the Forgejo release.
8. PyPI and the MCP Registry are Owen's gate. Prepare, validate, stop for his yes.

## Style

- Python 3.10+, `from __future__ import annotations`, type hints on public functions.
- Ruff, line length 110; generated `operations.py` / `models.py` are excluded.
- Errors: `ToolError` to the model, problem+json `traceId` preserved. Never print a key.
- SVG house style: dark ground `#0f1420`, ink `#e6ebf5`, read `#3ddc84`, write `#ff8a1f`,
  monospace labels, one accent rule. Extend `tools/build_diagrams.py`; do not restyle.
- No prose in generated files; the generator and `spec/` are the source.
