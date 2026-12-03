# Items

`items` — 11 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/items`

*Get all items* — operation `itemsV1_GetAll` — verified

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `name` | string |
| `description` | null |
| `imageUrl` | string |
| `grantIdentifier` | null |
| `grantContentId` | null |
| `grantContentName` | null |
| `type` | integer |
| `rarity` | integer |
| `isStackable` | boolean |
| `maxStack` | null |
| `isTradable` | boolean |
| `isMarketable` | boolean |
| `ownerCount` | integer |
| `totalQuantity` | integer |

Response DTO in the portal client: `Vi$1`.

## `POST /v1/items`

*Create items* — operation `itemsV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `X$9`.

## `GET /v1/items/grant-content-types`

*Get grant content types* — operation `itemsV1_GetGrantContentTypes` — verified

| Field | Type |
|---|---|
| `itemType` | integer |
| `contentType` | integer |

Response DTO in the portal client: `Oi$2`.

## `GET /v1/items/grantable-content`

*Get grantable content* — operation `itemsV1_GetGrantableContent` — verified

| Parameter | In |
|---|---|
| `type` | query |

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `name` | string |
| `addonName` | string |
| `primaryReference` | string |
| `labels` | array<string> |
| `gameModes` | array<string> |

Response DTO in the portal client: `Ui$2`.

## `DELETE /v1/items/{id}`

*Delete items* — operation `itemsV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/items/{id}`

*Get items* — operation `itemsV1_Get` — verified

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `name` | string |
| `description` | null |
| `imageUrl` | string |
| `grantIdentifier` | null |
| `grantContentId` | null |
| `grantContentName` | null |
| `type` | integer |
| `rarity` | integer |
| `isStackable` | boolean |
| `maxStack` | null |
| `isTradable` | boolean |
| `isMarketable` | boolean |
| `metadata` | null |

Response DTO in the portal client: `X$9`.

## `PUT /v1/items/{id}`

*Update items* — operation `itemsV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `DELETE /v1/items/{id}/image`

*Delete image items* — operation `itemsV1_DeleteImage` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/items/{id}/image`

*Download image* — operation `itemsV1_DownloadImage` — verified

| Parameter | In |
|---|---|
| `id` | path |

## `POST /v1/items/{id}/image`

*Upload image* — operation `itemsV1_UploadImage` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `X$9`.

## `GET /v1/items/{id}/owners`

*Get owners items* — operation `itemsV1_GetOwners` — verified

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `playerId` | string |
| `playerName` | string |
| `rpName` | null |
| `quantity` | integer |

Response DTO in the portal client: `Ri$2`.
