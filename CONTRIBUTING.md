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
- Forgejo is canonical. GitHub is read-only reference unless Owen approves a
  specific publish action.

## Tests

| Layer | Command | Needs a key |
|---|---|---|
| Offline | `uv run pytest` | no |
| Live read-only | `DXRP_LIVE=1 uv run pytest tests/test_mcp_server.py -k live` | yes |
| Protocol | SDK client `initialize()` and `discover()` | yes |
| Wheel | `uv build && uvx --from dist/*.whl dxrp-mcp --list-tools` | no |

## Style

- Ruff, line length 110, type hints on public functions.
- `from __future__ import annotations`.
- Errors to the model are `ToolError`; keep the problem+json `traceId`.
- Dark SVG house style: `#0f1420` ground, `#e6ebf5` ink, read `#3ddc84`,
  write `#ff8a1f`, monospace labels. Extend `tools/build_diagrams.py`.
- No prose in generated files, no secrets in any file.

## Release

1. All `--check` commands clean; `ruff` and `pytest` green.
2. `uv build`; clean-venv install and `dxrp-mcp --list-tools`.
3. Bump `src/dxrp_mcp/_version.py`; update `CHANGELOG.md`, `server.json` and the
   pinned `0.2.0` wheel/uvx references in `README.md` and `docs/install/*` (or
   replace them with a `X.Y.Z` placeholder when docs are regenerated).
4. Tag `vX.Y.Z`; attach wheel, sdist and `SHA256SUMS`.
5. PyPI and the MCP Registry are Owen's gate.
