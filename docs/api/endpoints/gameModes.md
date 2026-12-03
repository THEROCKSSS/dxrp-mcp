# Game (modes)

`gameModes` — 7 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/gamemodes`

*Get all game (modes)* — operation `gameModesV1_GetAll` — verified

| Parameter | In |
|---|---|
| `includePublic` | query |

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `name` | string |
| `description` | null |
| `visibility` | integer |
| `jobCount` | integer |
| `addonCount` | integer |
| `created` | string (date-time) |

Response DTO in the portal client: `pr$1`.

## `POST /v1/gamemodes`

*Create game (modes)* — operation `gameModesV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `ie$3`.

## `POST /v1/gamemodes/addon-upgrade-preview`

*Preview addon upgrade* — operation `gameModesV1_PreviewAddonUpgrade` — unprobed

Request body: JSON object.

Response DTO in the portal client: `ar$1`.

## `DELETE /v1/gamemodes/{id}`

*Delete game (modes)* — operation `gameModesV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/gamemodes/{id}`

*Get game (modes)* — operation `gameModesV1_Get` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `ie$3`.

## `PUT /v1/gamemodes/{id}`

*Update game (modes)* — operation `gameModesV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `POST /v1/gamemodes/{id}/apply`

*Apply* — operation `gameModesV1_Apply` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `br$1`.
