# Proposed update to the official API documentation

**Status:** proposal only. Not submitted to `dxura/dxrp`. Owen or the DXRP maintainers must
approve any upstream change before it is published.

**Target:** `docs/api/api-documentation.md` in `dxura/dxrp`, the source for <https://dxrp.net/docs/api/api-documentation>.

**Why:** the page is the public front door for the API, but it explicitly says the endpoint
 schema is not documented ("The full endpoint schema isn't documented yet."), and its only example uses a path that returns 404.

## Blocking fixes

### 1. Replace `/api/v1` with `/v1`

The page uses `/api/v1/players` in the authentication block and in every language example. The live API serves `/v1`; the `/api/v1` path answers `404 {"detail":"No such endpoint."}` in our live checks.

```diff
- GET /api/v1/players HTTP/1.1
+ GET /v1/players HTTP/1.1
```

The same replacement applies to all 5 snippets:

```diff
- https://api.dxrp.net/api/v1/players
+ https://api.dxrp.net/v1/players
```

### 2. Correct the authentication claim

The opening sentence says every request must be authenticated. That may be too broad: the catalog records 29 operations with an empty scope. Verify whether those accept keyless requests, then replace it with a three-way split.

```markdown
Most requests need two headers: `X-Api-Key` and `X-Tenant`. Operations with an empty
scope in the portal bundle may accept keyless requests; verify before publishing. Portal-
session operations cannot be called with an API key at all; use the portal.
```

### 3. Replace the devtools tenant recipe with an API call

The browser Network tab works, but it is brittle and leaks the tenant into screenshots.
In our live checks, `GET /v1/identity/me` is the authoritative source:

```bash
curl https://api.dxrp.net/v1/identity/me \
  -H "X-Api-Key: $DXRP_API_KEY" \
  -H "X-Tenant: $DXRP_TENANT"
```

```json
{"roles":["<tenant>:rank:apikey"],"tenantPermissions":{},"tenantFeatures":{}}
```

The prefix before `:rank:` is the tenant id. Keep the devtools method as a fallback, not
the primary instruction.

## Publish the endpoint schema

The page currently tells readers to open devtools and click around. Replace that section
with a generated reference:

```markdown
## Endpoints

The full schema for all 333 operations is published as OpenAPI 3.1 at
`/docs/api/openapi.yaml`. Browse by tag:

- Players and identity
- Servers, world and moderation
- Items, economy and store
- Addons, maps, gamemodes and rulesets

Each operation lists its method, path, scopes, parameters, request body and response.
```

Generate it from the same portal bundle the docs already rely on, and keep it next to
`api-documentation.md` so the two cannot drift.

## Error reference additions

Keep the status-code table but add the envelope and the cases that currently produce
confusing 404s:

```json
{
  "type": "https://tools.ietf.org/html/rfc9110#section-15.5.5",
  "title": "Not found",
  "status": 404,
  "detail": "No such endpoint.",
  "instance": "/v1/players",
  "traceId": "0HNQGB2EUFLU0:00000069"
}
```

- Add `204` (empty success) and `409` (conflict on a mutation).
- Say that an unauthenticated request can answer `404` before it reaches the route.
- Note that Cloudflare can answer `403 error_code: 1010` before the API sees the request.

## Scope table clarifications

- Add an "Operations" column, or link each scope to a generated tag page.
- Clarify `portal.access`: the catalog attaches it to 27 operations, of which 2 are session-only; state which identity/config/media/dashboard operations are key-callable.
- Clarify `players.view_incognito`: it appears in the scope table but no operation in the
  portal bundle uses it. Either attach it to the player-list operation or remove it from
  the public list.
- State that 15 write operations have no scope in the bundle, so their permission
  is not documented rather than implied.

## Suggested doc structure

1. Creating a key (keep).
2. Authentication (fix the public/keyed split, identity endpoint).
3. Rate limiting (keep).
4. Permissions (add the operation mapping and clarifications).
5. Endpoints (replace the devtools paragraph with the generated OpenAPI).
6. Errors (keep the table, add the envelope and trace id).
7. Examples (fix `/v1`, add one write example with a scope).
8. Changelog / version (new; link the generated reference version).

No upstream file was changed. This proposal is a working document for review.
