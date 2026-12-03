# Games

`games` — 9 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/polysta/games`

*List games* — operation `gamesV1_List` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `page` | query |
| `pageSize` | query |

Response DTO in the portal client: `Ot$8`.

## `POST /v1/polysta/games`

*Create games* — operation `gamesV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `C$2`.

## `DELETE /v1/polysta/games/{id}`

*Delete games* — operation `gamesV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/polysta/games/{id}`

*Get games* — operation `gamesV1_Get` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `Ut$6`.

## `PUT /v1/polysta/games/{id}`

*Update games* — operation `gamesV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `C$2`.

## `PUT /v1/polysta/games/{id}/thumbnail`

*Set thumbnail games* — operation `gamesV1_SetThumbnail` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `C$2`.

## `POST /v1/polysta/games/{id}/versions`

*Publish* — operation `gamesV1_Publish` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `Se$4`.

## `POST /v1/polysta/games/{id}/versions/{number}/publish`

*Set published games* — operation `gamesV1_SetPublished` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `number` | path |

Response DTO in the portal client: `C$2`.

## `GET /v1/polysta/games/{id}/versions/{number}/source`

*Get source games* — operation `gamesV1_GetSource` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `number` | path |

Response DTO in the portal client: `xt$6`.
