# Storage (administration)

`storageAdministration` — 3 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/administration/storage/objects`

*Get objects storage (administration)* — operation `storageAdministrationV1_GetObjects` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `search` | query |
| `tenantId` | query |
| `global` | query |
| `category` | query |
| `expiring` | query |
| `sort` | query |
| `descending` | query |
| `skip` | query |
| `take` | query |
| `bucket` | query |

Response DTO in the portal client: `Pt$6`.

## `GET /v1/administration/storage/overview`

*Get overview storage (administration)* — operation `storageAdministrationV1_GetOverview` — 401 (auth rejected)

Response DTO in the portal client: `wt$7`.

## `GET /v1/administration/storage/tenants`

*Get tenants storage (administration)* — operation `storageAdministrationV1_GetTenants` — 401 (auth rejected)

Response DTO in the portal client: `It$9`.
