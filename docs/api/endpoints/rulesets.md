# Rulesets

`rulesets` — 5 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/rulesets`

*Get all rulesets* — operation `rulesetsV1_GetAll` — verified

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `name` | string |
| `description` | string |
| `content` | string |
| `created` | string (date-time) |
| `lastModified` | string (date-time) |

Response DTO in the portal client: `E$5`.

## `POST /v1/rulesets`

*Create rulesets* — operation `rulesetsV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `E$5`.

## `DELETE /v1/rulesets/{id}`

*Delete rulesets* — operation `rulesetsV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/rulesets/{id}`

*Get rulesets* — operation `rulesetsV1_Get` — verified

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `name` | string |
| `description` | string |
| `content` | string |
| `created` | string (date-time) |
| `lastModified` | string (date-time) |

Response DTO in the portal client: `E$5`.

## `PUT /v1/rulesets/{id}`

*Update rulesets* — operation `rulesetsV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.
