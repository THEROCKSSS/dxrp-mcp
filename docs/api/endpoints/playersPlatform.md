# Players (platform)

`playersPlatform` — 5 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/platform/players`

*Get all players (platform)* — operation `playersPlatformV1_GetAll` — 403 (scope denied)

| Parameter | In |
|---|---|
| `search` | query |
| `onlineOnly` | query |
| `sortField` | query |
| `sortOrder` | query |
| `pageIndex` | query |
| `pageSize` | query |

Response DTO in the portal client: `Vr`.

## `GET /v1/platform/players/stats`

*Get stats players (platform)* — operation `playersPlatformV1_GetStats` — 403 (scope denied)

Response DTO in the portal client: `Jr$1`.

## `GET /v1/platform/players/{steamId}`

*Lookup* — operation `playersPlatformV1_Lookup` — 403 (scope denied)

| Parameter | In |
|---|---|
| `steamId` | path |

Response DTO in the portal client: `Ur$1`.

## `POST /v1/platform/players/{steamId}/global-ban`

*Global ban* — operation `playersPlatformV1_GlobalBan` — unprobed

| Parameter | In |
|---|---|
| `steamId` | path |

Request body: JSON object.

## `DELETE /v1/platform/players/{steamId}/global-ban/{sanctionId}`

*Remove global ban* — operation `playersPlatformV1_RemoveGlobalBan` — unprobed

| Parameter | In |
|---|---|
| `steamId` | path |
| `sanctionId` | path |
