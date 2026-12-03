# Errors

Successful responses are `200` (or `201` for creation, `204` for an empty
success). Everything else is RFC 7807 `application/problem+json`:

```json
{
  "type": "https://tools.ietf.org/html/rfc9110#section-15.5.5",
  "title": "Not found",
  "status": 404,
  "detail": "No such endpoint.",
  "instance": "/api/v1/players",
  "traceId": "0HNQGB2EUFLU0:00000069"
}
```

`traceId` is the server-side correlation id — quote it when reporting a problem
to the DXRP operators, not the timestamp.

## Status codes

| Code | Meaning | What to do |
|---|---|---|
| `200` | OK | — |
| `201` | Created | Read the `Location`/body for the new id |
| `204` | No content | Success with an empty body |
| `400` | Bad request | Body missing fields or wrong shape |
| `401` | Missing or wrong `X-Api-Key` / `x-tenant` | Check both headers |
| `403` | Key lacks the required scope | Check the key's scopes, then `/v1/identity/me` |
| `404` | Resource (or route) does not exist | See the 404 note below |
| `429` | Rate limit | Wait `Retry-After` seconds, then back off exponentially |
| `500` | Server fault | Report with the `traceId` |

## Two 404s that are not "missing endpoint"

1. **Unauthenticated requests can 404 rather than 401.** The API resolves the
   tenant before the route, so `GET /api/v1/players` with no headers answers
   `404 No such endpoint.` Send a valid key *and* tenant before concluding a
   path is wrong.
2. **Wrong base path.** The public docs use `/api/v1/...`; the live API serves
   `/v1/...`. Every route in this repository is relative to
   `https://api.dxrp.net`, so `https://api.dxrp.net/v1/players`.

## Cloudflare errors are not API errors

`api.dxrp.net` is fronted by Cloudflare. Two of its responses look like API
failures and are not:

| Body | Cause | Fix |
|---|---|---|
| `403` `cloudflare_error: true`, `error_code: 1010`, `browser_signature_banned` | Client signature (user agent) is blocked | Send a real browser `User-Agent`; add `Origin: https://dxrp.net` for browser-shaped clients |
| `403` Cloudflare HTML challenge | Managed challenge triggered | Use a browser session, or allow-list the client IP |

Neither is fixed by changing the API key.

## Rate limiting

10 requests per 10 seconds per key. Over that:

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 5
```

Honour `Retry-After`, then back off exponentially. Batch where the API allows
it (the `bulk` and `preview` endpoints exist for exactly this), and cache reads
— a player list that is five minutes old is usually good enough for a
dashboard and costs 1/60th of the requests.

## Error shapes by endpoint class

| Class | Errors to expect |
|---|---|
| List/detail reads | `401`, `403`, `404`, `429` |
| Mutations | `400` (validation), `403`, `404`, `409` (conflict), `429` |
| Bulk operations | `400` with a per-item error list |
| File/download endpoints | `404` for a missing object; the body is binary, not problem+json |
