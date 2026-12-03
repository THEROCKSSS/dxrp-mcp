# HANDOFF

**Repo:** `agentsoul/dxrp-mcp` on Forgejo (`http://192.168.0.190:3000`)
**Local checkout:** `hermes workspace/projects/dxrp-mcp`
**Updated:** 2026-12-03

## Where this is

Phase 0 (API reference) is complete and live-verified.

- `spec/inventory.json` — 333 operations, 263 paths, 321 DTOs, extracted from
  the live portal bundle `main-52U42TYN.js`.
- `spec/probes.json` — 147 GET operations probed against the live API,
  62 answered `200`, shapes recorded (no values).
- `spec/openapi.yaml` — OpenAPI 3.1, regenerated from the two above.
- `docs/api/` — overview, auth, scopes, errors, provenance, 59 per-tag
  endpoint pages.
- `docs/plan/` — MCP server and Discord bot designs.

## How to resume

```bash
cd "hermes workspace/projects/dxrp-mcp"
python tools/extract_from_portal.py --out spec/inventory.json
export DXRP_API_KEY=... DXRP_TENANT=...
python tools/probe_api.py --inventory spec/inventory.json --out spec/probes.json
python tools/build_docs.py
```

The key lives in the Hermes profile `.env` (`DXRP_API_KEY`), never in this repo.
Tenant: the uuid in the key's `roles` prefix, confirmed by `GET /v1/identity/me`.

## What is next, in order

1. `src/client` generated from `spec/openapi.yaml` (Phase 1 in ROADMAP.md).
2. `src/mcp` with `dxrp_players_online` first.
3. Then the Discord bot.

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

## Do not

- Commit a key, a tenant uuid, or any exported player record.
- Probe a write endpoint against production to "check" its shape.
- Regenerate docs without re-running the extractor — a stale `openapi.yaml`
  is worse than none.
