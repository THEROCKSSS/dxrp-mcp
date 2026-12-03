# Game (dependencies)

`gameDependencies` — 5 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/polysta/games/{id}/dependencies`

*List game (dependencies)* — operation `gameDependenciesV1_List` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `q$8`.

## `POST /v1/polysta/games/{id}/dependencies`

*Bind* — operation `gameDependenciesV1_Bind` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `q$8`.

## `PUT /v1/polysta/games/{id}/dependencies`

*Set game (dependencies)* — operation `gameDependenciesV1_Set` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `q$8`.

## `POST /v1/polysta/games/{id}/dependencies/resolve`

*Resolve* — operation `gameDependenciesV1_Resolve` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `Bt$7`.

## `DELETE /v1/polysta/games/{id}/dependencies/{assetId}`

*Unbind* — operation `gameDependenciesV1_Unbind` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `assetId` | path |

Response DTO in the portal client: `q$8`.
