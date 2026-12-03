# Platform (audit)

`platformAudit` — 1 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/administration/audit`

*List platform (audit)* — operation `platformAuditV1_List` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `tenantId` | query |
| `pageIndex` | query |
| `pageSize` | query |

Response DTO in the portal client: `ft$3`.
