# Cache

`cache` — 6 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `DELETE /v1/administration/cache`

*Clear* — operation `cacheV1_Clear` — unprobed

## `GET /v1/administration/cache/entries`

*Get entries cache* — operation `cacheV1_GetEntries` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `search` | query |
| `prefix` | query |
| `sort` | query |
| `descending` | query |
| `skip` | query |
| `take` | query |

Response DTO in the portal client: `bt$6`.

## `DELETE /v1/administration/cache/entry`

*Remove entry* — operation `cacheV1_RemoveEntry` — unprobed

| Parameter | In |
|---|---|
| `key` | query |

## `GET /v1/administration/cache/entry`

*Get entry cache* — operation `cacheV1_GetEntry` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `key` | query |

Response DTO in the portal client: `gt$5`.

## `GET /v1/administration/cache/prefixes`

*Get prefixes cache* — operation `cacheV1_GetPrefixes` — 401 (auth rejected)

Response DTO in the portal client: `mt$4`.

## `GET /v1/administration/cache/stats`

*Get stats cache* — operation `cacheV1_GetStats` — 401 (auth rejected)

Response DTO in the portal client: `dt$5`.
