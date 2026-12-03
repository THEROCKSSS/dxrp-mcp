# Factions

`factions` — 15 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/factions`

*Get all factions* — operation `factionsV1_GetAll` — verified

Response DTO in the portal client: `M$3`.

## `POST /v1/factions/cleanup`

*Cleanup* — operation `factionsV1_Cleanup` — unprobed

Request body: JSON object.

Response DTO in the portal client: `Di$2`.

## `GET /v1/factions/stale`

*Get stale factions* — operation `factionsV1_GetStale` — verified

| Parameter | In |
|---|---|
| `inactiveDays` | query |

Response DTO in the portal client: `M$3`.

## `GET /v1/factions/stats`

*Get stats factions* — operation `factionsV1_GetStats` — verified

| Parameter | In |
|---|---|
| `staleDays` | query |

| Field | Type |
|---|---|
| `totalFactions` | integer |
| `totalMembers` | integer |
| `totalTreasury` | integer |
| `totalExperience` | integer |
| `highestLevel` | integer |
| `staleFactions` | integer |
| `staleDays` | integer |
| `weeklyNetFlow` | integer |
| `largestMovements` | array<unknown> |

Response DTO in the portal client: `qi$3`.

## `GET /v1/factions/transactions`

*Get transactions factions* — operation `factionsV1_GetTransactions` — verified

| Parameter | In |
|---|---|
| `factionId` | query |
| `type` | query |
| `playerId` | query |
| `byMagnitude` | query |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<unknown> |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `Ei$3`.

## `GET /v1/factions/{id}`

*Get factions* — operation `factionsV1_Get` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `M$3`.

## `PUT /v1/factions/{id}`

*Update factions* — operation `factionsV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `j$7`.

## `POST /v1/factions/{id}/banner/remove`

*Remove banner* — operation `factionsV1_RemoveBanner` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `j$7`.

## `POST /v1/factions/{id}/disband`

*Disband* — operation `factionsV1_Disband` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `j$7`.

## `POST /v1/factions/{id}/experience`

*Grant experience* — operation `factionsV1_GrantExperience` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `j$7`.

## `POST /v1/factions/{id}/leader`

*Transfer leadership* — operation `factionsV1_TransferLeadership` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `j$7`.

## `POST /v1/factions/{id}/members/{playerId}/kick`

*Kick member* — operation `factionsV1_KickMember` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `playerId` | path |

Request body: JSON object.

Response DTO in the portal client: `j$7`.

## `PUT /v1/factions/{id}/members/{playerId}/role`

*Set member role* — operation `factionsV1_SetMemberRole` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `playerId` | path |

Request body: JSON object.

Response DTO in the portal client: `j$7`.

## `POST /v1/factions/{id}/treasury`

*Adjust balance* — operation `factionsV1_AdjustBalance` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `j$7`.

## `PUT /v1/factions/{id}/upgrades`

*Set upgrade level* — operation `factionsV1_SetUpgradeLevel` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `j$7`.
