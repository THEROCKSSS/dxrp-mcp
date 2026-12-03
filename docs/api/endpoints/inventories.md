# Inventories

`inventories` — 5 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `POST /v1/inventories/bulk`

*Bulk* — operation `inventoriesV1_Bulk` — unprobed

Request body: JSON object.

Response DTO in the portal client: `Ti$3`.

## `POST /v1/inventories/bulk/preview`

*Bulk preview* — operation `inventoriesV1_BulkPreview` — unprobed

Request body: JSON object.

Response DTO in the portal client: `Ci$3`.

## `GET /v1/inventories/{playerId}`

*Get inventory inventories* — operation `inventoriesV1_GetInventory` — verified

| Parameter | In |
|---|---|
| `playerId` | path |

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `definition` | object |
| `definition.id` | string (uuid) |
| `definition.name` | string |
| `definition.description` | null |
| `definition.imageUrl` | string |
| `definition.grantIdentifier` | null |
| `definition.grantContentId` | null |
| `definition.type` | integer |
| `definition.rarity` | integer |
| `definition.isTradable` | boolean |
| `definition.isStackable` | boolean |
| `definition.maxStack` | null |
| `quantity` | integer |

Response DTO in the portal client: `Ce$4`.

## `POST /v1/inventories/{playerId}/give`

*Give item* — operation `inventoriesV1_GiveItem` — unprobed

| Parameter | In |
|---|---|
| `playerId` | path |

Request body: JSON object.

Response DTO in the portal client: `Ce$4`.

## `POST /v1/inventories/{playerId}/take`

*Take item* — operation `inventoriesV1_TakeItem` — unprobed

| Parameter | In |
|---|---|
| `playerId` | path |

Request body: JSON object.
