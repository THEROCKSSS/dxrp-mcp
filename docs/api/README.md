# DXRP API reference

The DXRP network API: one multi-tenant REST API behind both the portal and the
game servers.

- **Base URL** — `https://api.dxrp.net` (every route below is `https://api.dxrp.net/v1/...`)
- **Auth** — two headers on every request: `X-Api-Key` and `x-tenant`
- **Format** — JSON in, JSON out; errors are RFC 7807 `application/problem+json`
- **Limit** — 10 requests per 10 seconds per key, `429` with `Retry-After`

> **The path is `/v1/`, not `/api/v1/`.** The public page at
> `dxrp.net/docs/api/api-documentation` shows `GET /api/v1/players`. That path
> answers `404 {"detail":"No such endpoint."}` against the live API. The portal's
> own client calls `https://api.dxrp.net/v1/players`. Use `/v1`.

## Pages

| Page | Contents |
|---|---|
| [authentication.md](authentication.md) | Keys, the tenant header, finding your tenant, safety rules |
| [scopes.md](scopes.md) | Every permission scope and which endpoints it gates |
| [official-docs-coverage.md](official-docs-coverage.md) | The official page vs this reference: covered, missing, scope parity, corrections |
| [official-docs-update.md](official-docs-update.md) | Unsubmitted proposal for `dxrp.net/docs/api/api-documentation` |
| [errors.md](errors.md) | Status codes, problem+json shapes, Cloudflare behaviour |
| [provenance.md](provenance.md) | How these docs were produced and what "verified" means |
| [endpoints/README.md](endpoints/README.md) | Every operation, grouped by tag |
| [`spec/openapi.yaml`](../../spec/openapi.yaml) | The same reference as an OpenAPI 3.1 document |

## Shape of the API

59 tags, 263 paths, 333 operations. The main groups:

| Group | What it covers |
|---|---|
| `players`, `playersPlatform` | Player list, profile, balance, level, notes, RP name, alt accounts |
| `servers` | Server inventory, restart, broadcast, snapshots, world, per-server token |
| `ranks` | Rank CRUD, permission catalogue, rank assignment |
| `sanctions` | Sanctions by player, issue, expire, flags |
| `factions` | Faction CRUD, members, treasury, upgrades, leader, disband |
| `items`, `inventories` | Item catalogue, grants, per-player inventories, bulk operations |
| `maps`, `gamemodes`, `rulesets` | Content configuration and map preview meshes |
| `addons` | Addon definitions, revisions, entitlements, reviews, screenshots |
| `store`, `products`, `billing`, `payout`, `monetization` | Commerce |
| `audit`, `logs` | Audit events, entity logs, server logs |
| `public` | The unauthenticated surface the marketing site and server browser use |
| `administration`, `platform` | Network-wide admin: tenants, users, feature flags, cache, storage |

## Versioning

The client is generated from an NSwag specification, so the API is
operation-oriented rather than resource-shaped in places
(`POST /v1/players/{id}/age`, `GET /v1/factions/stale`). Do not assume a
CRUD shape from a path.

## Regenerating

The reference is generated, not hand-written:

```bash
python tools/extract_from_portal.py --out spec/inventory.json   # from the portal bundle
python tools/probe_api.py --inventory spec/inventory.json --out spec/probes.json
python tools/build_docs.py                                      # OpenAPI + endpoint pages
```

Re-run it when the portal ships a new bundle. `spec/inventory.json` records the
bundle URL and the extraction timestamp, so a stale reference is visible.
