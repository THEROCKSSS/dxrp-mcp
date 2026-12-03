# Assets

`assets` — 8 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/polysta/assets`

*List assets* — operation `assetsV1_List` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `search` | query |
| `kind` | query |
| `tag` | query |
| `page` | query |
| `pageSize` | query |

Response DTO in the portal client: `Ne$3`.

## `POST /v1/polysta/assets`

*Create assets* — operation `assetsV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `V$6`.

## `POST /v1/polysta/assets/without-preview`

*Without preview* — operation `assetsV1_WithoutPreview` — unprobed

Request body: JSON object.

Response DTO in the portal client: `k$3`.

## `DELETE /v1/polysta/assets/{id}`

*Delete assets* — operation `assetsV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/polysta/assets/{id}`

*Get assets* — operation `assetsV1_Get` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `V$6`.

## `PUT /v1/polysta/assets/{id}`

*Update assets* — operation `assetsV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `V$6`.

## `POST /v1/polysta/assets/{id}/copy`

*Copy* — operation `assetsV1_Copy` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `V$6`.

## `GET /v1/polysta/assets/{id}/usage`

*Usage* — operation `assetsV1_Usage` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `Lt$6`.
