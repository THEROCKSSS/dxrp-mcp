# Public

`public` — 18 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/public/announcements`

*Get announcements public* — operation `publicV1_GetAnnouncements` — verified

| Parameter | In |
|---|---|
| `tenantId` | query |

## `GET /v1/public/balances/top`

*Get top balances* — operation `publicV1_GetTopBalances` — verified

| Parameter | In |
|---|---|
| `tenantId` | query |

Response DTO in the portal client: `x$4`.

## `GET /v1/public/checkout`

*Redirect to checkout* — operation `publicV1_RedirectToCheckout` — 400 (bad request for the probed id)

| Parameter | In |
|---|---|
| `tenant` | query |
| `product` | query |
| `returnUrl` | query |
| `coupon` | query |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `errors` | object |
| `errors.tenant` | array<string> |
| `errors.returnUrl` | array<string> |
| `traceId` | string |

## `GET /v1/public/gamemode/default`

*Get default game mode* — operation `publicV1_GetDefaultGameMode` — 403 (scope denied)

| Field | Type |
|---|---|
| `title` | string |
| `status` | integer |
| `detail` | string |
| `instance` | string |
| `traceId` | string |

Response DTO in the portal client: `ie$3`.

## `GET /v1/public/landing`

*Get landing data* — operation `publicV1_GetLandingData` — verified

| Field | Type |
|---|---|
| `totalServers` | integer |
| `tenants` | integer |
| `uniquePlayers` | integer |
| `currentPlayers` | integer |
| `totalHoursPlayed` | integer |

Response DTO in the portal client: `wr$1`.

## `GET /v1/public/leaderboard`

*Get leaderboard public* — operation `publicV1_GetLeaderboard` — verified

| Parameter | In |
|---|---|
| `tenantId` | query |
| `stat` | query |
| `activeOnly` | query |

Response DTO in the portal client: `Ar$1`.

## `GET /v1/public/market/addons`

*Get public addons* — operation `publicV1_GetPublicAddons` — verified

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |
| `search` | query |
| `sort` | query |
| `networkIdentifier` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].id` | string (uuid) |
| `items[].name` | string |
| `items[].identifier` | string |
| `items[].networkIdentifier` | string |
| `items[].networkName` | string |
| `items[].isOwnedByCallingNetwork` | boolean |
| `items[].description` | string |
| `items[].price` | integer |
| `items[].usageCount` | integer |
| `items[].thumbnailUrl` | string |
| `items[].about` | string |
| `items[].sboxIdentifier` | string |
| `items[].videoUrl` | string |
| `items[].screenshotUrls` | array<unknown> |
| `items[].latestRevision` | null |
| `items[].reviewSummary` | object |
| `items[].created` | string (date-time) |
| `items[].lastModified` | string (date-time) |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `Ir`.

## `GET /v1/public/market/addons/{networkIdentifier}/{addonIdentifier}`

*Get public addon* — operation `publicV1_GetPublicAddon` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `networkIdentifier` | path |
| `addonIdentifier` | path |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `Ue$4`.

## `GET /v1/public/market/addons/{networkIdentifier}/{addonIdentifier}/reviews`

*Get public addon reviews* — operation `publicV1_GetPublicAddonReviews` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `networkIdentifier` | path |
| `addonIdentifier` | path |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `ne$4`.

## `GET /v1/public/market/networks/{identifier}`

*Get public network* — operation `publicV1_GetPublicNetwork` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `identifier` | path |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `kr`.

## `GET /v1/public/market/networks/{networkIdentifier}/products`

*Get public products* — operation `publicV1_GetPublicProducts` — verified

| Parameter | In |
|---|---|
| `networkIdentifier` | path |

Response DTO in the portal client: `R$3`.

## `GET /v1/public/media`

*Get media feed* — operation `publicV1_GetMediaFeed` — verified

| Parameter | In |
|---|---|
| `sort` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].id` | integer |
| `items[].authorSteamId` | string |
| `items[].authorName` | string |
| `items[].networkId` | string (uuid) |
| `items[].networkName` | string |
| `items[].caption` | string |
| `items[].mediaUrl` | string |
| `items[].contentType` | string |
| `items[].durationSeconds` | null |
| `items[].publishedAt` | string (date-time) |
| `items[].upvotes` | integer |
| `items[].commentCount` | integer |
| `items[].comments` | array<unknown> |
| `generatedAt` | string (date-time) |

Response DTO in the portal client: `yr$1`.

## `GET /v1/public/motd/{serverId}`

*Get motd data* — operation `publicV1_GetMotdData` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `serverId` | path |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `vr`.

## `GET /v1/public/players/count`

*Get player count* — operation `publicV1_GetPlayerCount` — verified

## `GET /v1/public/playtime/top`

*Get top playtime* — operation `publicV1_GetTopPlaytime` — verified

| Parameter | In |
|---|---|
| `tenantId` | query |

Response DTO in the portal client: `x$4`.

## `GET /v1/public/ruleset`

*Get ruleset public* — operation `publicV1_GetRuleset` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `rulesetId` | query |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `E$5`.

## `GET /v1/public/servers`

*Get servers public* — operation `publicV1_GetServers` — verified

| Field | Type |
|---|---|
| `name` | string |
| `network` | string |
| `description` | string |
| `gameMode` | string |
| `ruleset` | string (uuid) |
| `playerCount` | integer |

Response DTO in the portal client: `Sr$1`.

## `GET /v1/public/streaks/top`

*Get top streak* — operation `publicV1_GetTopStreak` — verified

| Parameter | In |
|---|---|
| `tenantId` | query |

Response DTO in the portal client: `x$4`.
