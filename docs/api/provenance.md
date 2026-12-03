# Provenance — how these docs were produced

Every claim in this reference is traceable to one of two sources, and each
operation records which one produced it.

## Source 1 — the portal's generated client (all 333 operations)

The DXRP portal is an Angular application that ships an **NSwag-generated
TypeScript client**. That client is a machine-readable description of the
server: one wrapper method per operation, carrying the verb, the path template,
every query and path parameter name, and the response DTO for the call.

`tools/extract_from_portal.py` downloads the live bundle and extracts:

| Extracted | Count |
|---|---|
| Operations (verb + path) | 333 |
| Distinct paths | 263 |
| Response DTOs | 321 |
| Operations with a known response DTO | 230 |
| Tags (domains) | 59 |

This is why the reference is complete where the public documentation is not:
the portal must call every endpoint it uses, so the client enumerates them.

What the bundle **cannot** tell us: TypeScript types are erased at build time,
so a `string` and a `number` are indistinguishable in the compiled class. The
extractor recovers dates (`new Date(...)`), arrays (`.map(...)`) and nested
objects (`fromJS`), and marks everything else `unknown` rather than guessing.

## Source 2 — live probes (the verified column)

`tools/probe_api.py` calls the real API with a real key and records each
response as a **shape** — field names and types, never values. No player name,
balance, Steam id or tenant identifier is written to this repository.

| Probe outcome (GET operations only) | Count |
|---|---|
| GET operations in the inventory | 151 |
| Probed | 147 |
| Answered `200` — **verified** | 62 |
| `401` — needs a portal session, not an API key | 39 |
| `404` — id not present in this tenant (empty collection) | 24 |
| `403` — the key lacks the scope | 15 |
| `400` — required query parameter missing | 6 |
| `500` — a genuine server-side fault | 1 |
| Skipped — no id to substitute | 4 |

The last four categories are as informative as the `200`s:

- **39 × 401** cluster in `administration`, `accountsAdministration`, `cache`,
  `storageAdministration`, `changelogAdministration`, `billingAdministration`,
  `coreTenants`, `notifications`, `platformAudit`, `assets` and
  `gameDependencies`. Those routes require a **portal session cookie**, not an
  API key — an API-key integration cannot reach them at all. That is a design
  fact worth knowing before anyone promises an "admin MCP tool".
- **15 × 403** are the scope gate working as designed (`platform/*`, `media`,
  `playersPlatform`).
- **24 × 404** are mostly empty collections in this tenant — a map list that
  answers `[]` cannot supply a `{mapId}`. The operations are real; only the id
  was missing.

**Write operations are deliberately not probed.** None of the 182 non-GET
operations was called: this documentation was produced against a live
production network, and a documentation job must not mutate it. Their paths,
verbs, parameters and response DTOs come from source 1, and their pages say
`unprobed`.

## Reproducing

```bash
python tools/extract_from_portal.py --out spec/inventory.json   # no credentials
export DXRP_API_KEY=... DXRP_TENANT=...                          # never committed
python tools/probe_api.py --inventory spec/inventory.json --out spec/probes.json
python tools/build_docs.py
```

`spec/inventory.json` carries the bundle URL and timestamp of the extraction.
`spec/probes.json` carries the probe timestamp and the base URL. A reference
older than the current bundle is visible, not silent.

## Known gaps

1. **Types for 91 operations with no response DTO**, and for DTO fields the
   bundle erases. Filled in by probes where the tenant has data.
2. **Write-side request bodies.** The client sends `body: JSON.stringify(t)`
   where `t` is a TS interface that does not survive compilation. Request
   bodies are documented as "JSON object" until a safe staging tenant allows
   probing them.
3. **Id-less collections** (`maps`, `media`, some `polysta`) in this tenant —
   their detail endpoints stay unverified.
4. **One server fault**: `GET /v1/dashboard/player` answered `500` during the
   probe run and is recorded as such rather than hidden.
