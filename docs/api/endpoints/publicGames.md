# Public (games)

`publicGames` — 4 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/public/polysta/games`

*Discover* — operation `publicGamesV1_Discover` — verified

| Parameter | In |
|---|---|
| `search` | query |
| `tag` | query |
| `sort` | query |
| `page` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].slug` | string |
| `items[].name` | string |
| `items[].description` | null |
| `items[].thumbnailUrl` | string |
| `items[].tags` | array<unknown> |
| `items[].playCount` | integer |
| `items[].published` | string (date-time) |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `jt$7`.

## `GET /v1/public/polysta/games/tags`

*Tags* — operation `publicGamesV1_Tags` — verified

Response DTO in the portal client: `Jt$4`.

## `GET /v1/public/polysta/games/{slug}`

*Get public (games)* — operation `publicGamesV1_Get` — unprobed

| Parameter | In |
|---|---|
| `slug` | path |

Response DTO in the portal client: `Vt$5`.

## `POST /v1/public/polysta/games/{slug}/plays`

*Play* — operation `publicGamesV1_Play` — unprobed

| Parameter | In |
|---|---|
| `slug` | path |
