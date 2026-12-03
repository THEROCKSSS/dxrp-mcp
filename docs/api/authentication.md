# Authentication

Every request to `https://api.dxrp.net` carries two headers:

```http
GET /v1/players HTTP/1.1
Host: api.dxrp.net
X-Api-Key: <your key>
x-tenant: <tenant uuid>
Accept: application/json
Content-Type: application/json
User-Agent: <a real browser UA, see below>
```

Both header names are case-insensitive on the wire, but the API and its
Cloudflare front accept the exact spellings above.

## Getting a key

In the portal: **Network → API Keys → + New Key**.

| Field | Notes |
|---|---|
| Description | Label the consumer (`discord-bot`, `mcp-server`, `whitelist-sync`) |
| Expiry | `Never` or a date |
| Permissions | Grant only the scopes the integration needs — see [scopes.md](scopes.md) |

The key is shown **once**. Copy it into a secret store immediately; the portal
cannot show it again. `Revoke` kills one key, `Revoke All` kills every key on
the network.

> A key cannot grant more than the account that created it already has. A key
> is a delegation, not an escalation.

## The tenant header

DXRP is multi-tenant: one API serves many networks, and `x-tenant` selects
yours. A request without it, or with someone else's tenant id, is rejected or
scoped to nothing.

Find it in the portal: **F12 → Network → any request to the API → request
headers → `x-tenant`**. It is a UUID.

An API key's own identity reports the tenants it can act for:

```http
GET /v1/identity/me
{"id":"…","isApiKey":true,"roles":["<tenant>:rank:apikey"],"tenantPermissions":{},"tenantFeatures":{}}
```

The `<tenant>` prefix in `roles` is the tenant id that key belongs to.

## Behaviour worth knowing

- **A missing key and an unknown route look the same.** Unauthenticated
  requests to a real path can answer `404 {"detail":"No such endpoint."}`
  rather than `401`, because the tenant is resolved before the route. Do not
  read a 404 as "this endpoint does not exist" until the same request with a
  valid key and tenant also 404s.
- **Cloudflare blocks non-browser clients.** `api.dxrp.net` sits behind
  Cloudflare with a browser-signature rule: a default Python `urllib` or a bare
  `curl` user agent gets `403` with
  `cloudflare error 1010 "browser_signature_banned"`. Send a normal browser
  `User-Agent` (and, from a browser-like client, `Origin: https://dxrp.net`).
  This is a network-front policy, not an API auth failure — the same key works
  the moment the headers look like a browser.
- **Keys are per-network.** A key minted in one tenant does not read another
  tenant's players, factions or store.

## What never goes in this repository

No key, no tenant id belonging to a customer, no exported player data. The
extractor and generator need no credentials at all; only `tools/probe_api.py`
does, and it reads them from `DXRP_API_KEY` / `DXRP_TENANT` in the environment
and writes response *shapes* — field names and types — never values.
