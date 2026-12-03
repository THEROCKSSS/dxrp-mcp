# Ranks

`ranks` — 7 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/ranks`

*Get all ranks* — operation `ranksV1_GetAll` — verified

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `name` | string |
| `color` | integer |
| `order` | integer |
| `isDefault` | boolean |
| `permissions` | array<string> |
| `inheritsFromId` | string (uuid) |
| `flags` | integer |
| `serverIds` | array<unknown> |

Response DTO in the portal client: `F$5`.

## `POST /v1/ranks`

*Create ranks* — operation `ranksV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `F$5`.

## `POST /v1/ranks/assign/{playerId}`

*Set ranks ranks* — operation `ranksV1_SetRanks` — unprobed

| Parameter | In |
|---|---|
| `playerId` | path |

Request body: JSON object.

## `GET /v1/ranks/permissions`

*Get permissions ranks* — operation `ranksV1_GetPermissions` — verified

| Field | Type |
|---|---|
| `identifier` | string |
| `name` | string |
| `description` | string |
| `category` | string |
| `isAddonPermission` | boolean |
| `addonName` | null |

Response DTO in the portal client: `Xr$1`.

## `DELETE /v1/ranks/{id}`

*Delete ranks* — operation `ranksV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/ranks/{id}`

*Get ranks* — operation `ranksV1_Get` — verified

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `name` | string |
| `color` | integer |
| `order` | integer |
| `isDefault` | boolean |
| `permissions` | array<string> |
| `inheritsFromId` | string (uuid) |
| `flags` | integer |
| `serverIds` | array<unknown> |

Response DTO in the portal client: `F$5`.

## `PUT /v1/ranks/{id}`

*Update ranks* — operation `ranksV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.
