# Players

`players` — 8 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/players`

*Get all players* — operation `playersV1_GetAll` — verified

| Parameter | In |
|---|---|
| `search` | query |
| `rankIds` | query |
| `onlineOnly` | query |
| `sortField` | query |
| `sortOrder` | query |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].id` | string |
| `items[].name` | string |
| `items[].rpName` | null |
| `items[].rankId` | null |
| `items[].rankName` | null |
| `items[].rankColor` | null |
| `items[].rankIds` | array<unknown> |
| `items[].balance` | integer |
| `items[].playTime` | integer |
| `items[].joined` | string (date-time) |
| `items[].lastSeen` | string (date-time) |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `Tr`.

## `GET /v1/players/alt`

*Get players with alts* — operation `playersV1_GetPlayersWithAlts` — verified

| Field | Type |
|---|---|
| `matchType` | integer |
| `players` | array<object> |
| `players[].id` | string |
| `players[].name` | string |
| `players[].rpName` | null |
| `players[].rankId` | null |
| `players[].rankName` | null |
| `players[].rankColor` | null |
| `players[].rankIds` | array<unknown> |
| `players[].balance` | integer |
| `players[].playTime` | integer |
| `players[].joined` | string (date-time) |
| `players[].lastSeen` | string (date-time) |

Response DTO in the portal client: `qr`.

## `GET /v1/players/{id}`

*Get players* — operation `playersV1_Get` — verified

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `avatarUrl` | string |
| `notes` | null |
| `level` | integer |
| `sanctions` | array<unknown> |
| `currentServers` | array<unknown> |
| `ranks` | array<unknown> |
| `id` | string |
| `name` | string |
| `rpName` | null |
| `rankId` | null |
| `rankName` | null |
| `rankColor` | null |
| `rankIds` | array<unknown> |
| `balance` | integer |
| `playTime` | integer |
| `joined` | string (date-time) |
| `lastSeen` | string (date-time) |

Response DTO in the portal client: `Br$1`.

## `POST /v1/players/{id}/age`

*Get account age* — operation `playersV1_GetAccountAge` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `POST /v1/players/{id}/balance`

*Set balance players* — operation `playersV1_SetBalance` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `POST /v1/players/{id}/level`

*Set level players* — operation `playersV1_SetLevel` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `POST /v1/players/{id}/notes`

*Set notes players* — operation `playersV1_SetNotes` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `POST /v1/players/{id}/rpname`

*Set rp name* — operation `playersV1_SetRpName` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.
