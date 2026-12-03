# Store

`store` — 4 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/store`

*List store* — operation `storeV1_List` — verified

| Parameter | In |
|---|---|
| `prefix` | query |

| Field | Type |
|---|---|
| `key` | string |
| `value` | string |
| `expiresAt` | null |

Response DTO in the portal client: `xe$2`.

## `DELETE /v1/store/{key}`

*Delete store* — operation `storeV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `key` | path |

## `GET /v1/store/{key}`

*Get store* — operation `storeV1_Get` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `key` | path |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `xe$2`.

## `PUT /v1/store/{key}`

*Set store* — operation `storeV1_Set` — unprobed

| Parameter | In |
|---|---|
| `key` | path |

Request body: JSON object.
