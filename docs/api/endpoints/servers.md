# Servers

`servers` — 13 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/servers`

*Get all servers* — operation `serversV1_GetAll` — verified

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `version` | string |
| `name` | string |
| `players` | array<unknown> |
| `maxConcurrentPlayers` | integer |
| `created` | string (date-time) |
| `uptime` | string |
| `lastPulse` | string (date-time) |
| `hostStats` | object |
| `hostStats.outBytesPerSecond` | integer |
| `hostStats.inBytesPerSecond` | integer |
| `hostStats.fps` | integer |
| `hostStats.avg30SecFps` | integer |
| `hostStats.min30SecFps` | integer |

Response DTO in the portal client: `Ht$7`.

## `POST /v1/servers`

*Create servers* — operation `serversV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `je$3`.

## `DELETE /v1/servers/{id}`

*Delete servers* — operation `serversV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/servers/{id}`

*Get servers* — operation `serversV1_Get` — verified

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `version` | string |
| `name` | string |
| `description` | string |
| `players` | array<unknown> |
| `uniquePlayers` | array<string> |
| `onlinePlayers` | array<unknown> |
| `maxConcurrentPlayers` | integer |
| `maxPlayers` | integer |
| `mapId` | string (uuid) |
| `rulesetId` | string (uuid) |
| `gameModeId` | string (uuid) |
| `whitelistRankIds` | array<unknown> |
| `created` | string (date-time) |
| `uptime` | string |
| `lastPulse` | string (date-time) |
| `autoRestartUtcMinutes` | null |
| `hostStats` | object |
| `hostStats.outBytesPerSecond` | integer |
| `hostStats.inBytesPerSecond` | integer |
| `hostStats.fps` | integer |
| `hostStats.avg30SecFps` | integer |
| `hostStats.min30SecFps` | integer |
| `latestSnapshotTimestamp` | string (date-time) |
| `inheritedConfig` | string |
| `configManifest` | object |
| `configManifest.configIdentifier` | integer |
| `configManifest.defaultConfig` | string |
| `configManifest.fields` | array<object> |
| `overrideConfig` | string |

Response DTO in the portal client: `je$3`.

## `PUT /v1/servers/{id}`

*Update servers* — operation `serversV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `PUT /v1/servers/{id}/auto-restart`

*Set auto restart* — operation `serversV1_SetAutoRestart` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `utcMinutes` | query |

## `POST /v1/servers/{id}/broadcast`

*Broadcast* — operation `serversV1_Broadcast` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `POST /v1/servers/{id}/restart`

*Restart* — operation `serversV1_Restart` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `delaySeconds` | query |
| `reason` | query |

## `DELETE /v1/servers/{id}/snapshot`

*Clear snapshot* — operation `serversV1_ClearSnapshot` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/servers/{id}/snapshot`

*Get snapshot servers* — operation `serversV1_GetSnapshot` — verified

| Parameter | In |
|---|---|
| `id` | path |

## `PUT /v1/servers/{id}/snapshot`

*Upload snapshot* — operation `serversV1_UploadSnapshot` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `GET /v1/servers/{id}/token`

*Generate token* — operation `serversV1_GenerateToken` — verified

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/servers/{id}/world`

*Get world servers* — operation `serversV1_GetWorld` — verified

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `serverName` | string |
| `sample` | null |
| `mapBounds` | null |
| `mapId` | string (uuid) |
| `mapMeshUpdated` | null |
| `canExportMap` | boolean |
| `mapExportPending` | boolean |

Response DTO in the portal client: `Xt$5`.
