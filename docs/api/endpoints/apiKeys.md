# Api (keys)

`apiKeys` — 4 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `DELETE /v1/apikeys`

*Revoke all* — operation `apiKeysV1_RevokeAll` — unprobed

## `GET /v1/apikeys`

*Get all api (keys)* — operation `apiKeysV1_GetAll` — verified

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `description` | string |
| `expires` | null |
| `created` | string (date-time) |
| `permissions` | array<string> |

Response DTO in the portal client: `li$3`.

## `POST /v1/apikeys`

*Create api (keys)* — operation `apiKeysV1_Create` — unprobed

Request body: JSON object.

## `DELETE /v1/apikeys/{id}`

*Revoke* — operation `apiKeysV1_Revoke` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
