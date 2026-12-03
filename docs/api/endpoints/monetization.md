# Monetization

`monetization` — 2 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/monetization/breakdown`

*Get breakdown monetization* — operation `monetizationV1_GetBreakdown` — verified

Response DTO in the portal client: `mi$3`.

## `GET /v1/monetization/sales`

*Get sales monetization* — operation `monetizationV1_GetSales` — verified

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<unknown> |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `ai$3`.
