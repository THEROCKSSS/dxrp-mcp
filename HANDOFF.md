# HANDOFF

**Repo:** `agentsoul/dxrp-mcp` (self-hosted Forgejo)
**Local checkout:** this repository
**Updated:** 2026-12-03

## Where this is

Phase 0 (API reference) is complete and live-verified on `main`.

The client and MCP server are implemented on branches that are open as PRs, not
yet merged:

| Branch | PR | What it adds |
|---|---|---|
| `familiar/tool-catalog` | #2 | `spec/tools.json`, `tools/build_catalog.py`, `docs/tools/index.html` |
| `familiar/typed-client` | #3 | `src/dxrp_client/`, `tools/gen_client.py`, contract tests |
| `familiar/mcp-server-2` | #4 | `src/dxrp_mcp/`, end-to-end tests, SVG artwork |

#4 is stacked on #3; merge order is #2 → #3 → #4.

What exists on `#4`:

- `spec/inventory.json` — 333 operations, 263 paths, 321 DTOs, extracted from
  the live portal bundle `main-52U42TYN.js`.
- `spec/probes.json` — 147 GET operations probed against the live API,
  74 answered `200`, shapes recorded (no values).
- `spec/tools.json` — one MCP tool per operation, ten groups, read/write split,
  scope and verification state.
- `spec/openapi.yaml` — OpenAPI 3.1, regenerated from the inventory and probes.
- `src/dxrp_client/` — generated typed client, token bucket, retries, write gate.
- `src/dxrp_mcp/` — stdio MCP server: 333 tools, three resources, two prompts,
  scope gating, `--read-only`, `--list-tools`.
- `docs/api/` — overview, auth, scopes, errors, provenance, 59 per-tag pages.
- `docs/plan/` — MCP server and Discord bot designs.

## How to resume

```bash
cd "hermes workspace/projects/dxrp-mcp"
python tools/extract_from_portal.py --out spec/inventory.json
export DXRP_API_KEY=... DXRP_TENANT=...
python tools/probe_api.py --inventory spec/inventory.json --out spec/probes.json
python tools/build_docs.py
python tools/build_catalog.py
python tools/build_svgs.py
```

The key lives in the Hermes profile `.env` (`DXRP_API_KEY`), never in this repo.
Tenant: the uuid in the key's `roles` prefix, confirmed by `GET /v1/identity/me`.

## Current verification state

```bash
cd "hermes workspace/projects/dxrp-mcp"
uv run --with pytest python -m pytest
# 23 passed, 77 skipped
ruff check src/dxrp_mcp tests tools/build_catalog.py tools/build_diagrams.py
# All checks passed!
python tools/build_diagrams.py --check
# diagrams are up to date
```

The 77 skips are live tests waiting on `DXRP_LIVE=1` plus the parameterised
live-shape cases. The listed tool counts are 279 by default, 333 with
`--include-session-only --allow-unverified-scopes`, and 115 with `--read-only`.

PR #4's base is `familiar/integration` (the merge of #2 and #3) so the review
sees the server and docs diff rather than the generated catalog and client.
Merge order is still #2 → #3 → #4.

## What is next, in order

1. Get a review verdict on #2, #3 and #4 and merge them in that order.
2. Package the project (`pyproject.toml` build backend, entry point, package
   data) so it runs from a wheel without a checkout.
3. Move the server to the official MCP SDK, support the current protocol
   revision alongside older handshake clients, and add Streamable HTTP.
4. Read-only default, toolset scoping, `session_only` filtering, `dxrp-mcp doctor`.
5. CI, `AGENTS.md` + `CLAUDE.md`, architecture docs and generated diagrams.
6. `v1.0.0`, release assets, PyPI and the MCP Registry.

See `ROADMAP.md` Phase 5.

## Traps already found (do not rediscover)

- Base path is `/v1`, **not** `/api/v1`. The public docs are wrong; the live
  API answers `404 No such endpoint.` on the `/api/v1` form.
- Cloudflare blocks non-browser user agents with `error 1010
  browser_signature_banned`. Send a browser `User-Agent` and
  `Origin: https://dxrp.net`.
- Unauthenticated requests can answer `404` instead of `401`, because the
  tenant resolves before the route.
- The `administration`, `cache`, `storage`, `coreTenants`, `assets` and
  `gameDependencies` groups need a **portal session cookie**, not an API key
  (39 × `401` in the probe run). An API-key tool cannot reach them.
- `GET /v1/dashboard/player` answered `500` on 2026-12-03 — a server fault,
  recorded in `spec/probes.json`.
- Rate limit is 10 requests / 10 s per key; the prober spaces calls
  `1.05 s` apart and must keep doing so.
- The full `--list-tools` payload is 301 KB (333 tools). It is not a free
  context cost; scope the listing before shipping it to an agent.

## Do not

- Commit a key, a tenant uuid, or any exported player record.
- Probe a write endpoint against production to "check" its shape.
- Regenerate docs without re-running the extractor — a stale `openapi.yaml`
  is worse than none.
- Hand-edit `src/dxrp_client/operations.py`, `models.py`, `spec/tools.json` or
  the generated SVGs; use the `tools/` generators.
