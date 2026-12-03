# Sanctions

`sanctions` — 5 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/sanctions`

*Get all sanctions* — operation `sanctionsV1_GetAll` — verified

| Parameter | In |
|---|---|
| `playerIdFilter` | query |
| `typeFilter` | query |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].id` | string (uuid) |
| `items[].playerId` | string |
| `items[].created` | string (date-time) |
| `items[].type` | integer |
| `items[].reason` | string |
| `items[].notes` | string |
| `items[].isGlobal` | boolean |
| `items[].state` | integer |
| `items[].flags` | integer |
| `items[].duration` | null |
| `items[].servedMinutes` | integer |
| `items[].createdBy` | null |
| `items[].lastModified` | string (date-time) |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `ci$3`.

## `POST /v1/sanctions/player/{playerId}`

*Sanction player* — operation `sanctionsV1_SanctionPlayer` — unprobed

| Parameter | In |
|---|---|
| `playerId` | path |

Request body: JSON object.

## `DELETE /v1/sanctions/{id}`

*Pardon* — operation `sanctionsV1_Pardon` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `POST /v1/sanctions/{id}/expire`

*Expire* — operation `sanctionsV1_Expire` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `POST /v1/sanctions/{id}/flags`

*Update flags sanctions* — operation `sanctionsV1_UpdateFlags` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.
