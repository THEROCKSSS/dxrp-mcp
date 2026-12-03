# Public (assets)

`publicAssets` — 5 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/public/polysta/assets`

*List public (assets)* — operation `publicAssetsV1_List` — verified

| Parameter | In |
|---|---|
| `search` | query |
| `kind` | query |
| `tag` | query |
| `sort` | query |
| `page` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].id` | string (uuid) |
| `items[].ownerId` | string (uuid) |
| `items[].name` | string |
| `items[].description` | null |
| `items[].kind` | integer |
| `items[].fileName` | string |
| `items[].tags` | array<unknown> |
| `items[].visibility` | integer |
| `items[].downloadCount` | integer |
| `items[].latest` | object |
| `items[].created` | string (date-time) |
| `items[].lastModified` | string (date-time) |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `Ne$3`.

## `GET /v1/public/polysta/assets/{id}`

*Get public (assets)* — operation `publicAssetsV1_Get` — verified

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `ownerId` | string (uuid) |
| `name` | string |
| `description` | null |
| `kind` | integer |
| `fileName` | string |
| `tags` | array<unknown> |
| `visibility` | integer |
| `downloadCount` | integer |
| `latest` | object |
| `latest.assetId` | string (uuid) |
| `latest.number` | integer |
| `latest.hash` | string |
| `latest.size` | integer |
| `latest.fileUrl` | string |
| `latest.previewUrl` | string |
| `latest.bounds` | object |
| `latest.import` | null |
| `latest.requires` | object |
| `latest.notes` | null |
| `latest.manifestUrl` | string |
| `latest.created` | string (date-time) |
| `latest.createdBy` | string |
| `created` | string (date-time) |
| `lastModified` | string (date-time) |

Response DTO in the portal client: `V$6`.

## `POST /v1/public/polysta/assets/{id}/downloads`

*Download* — operation `publicAssetsV1_Download` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/public/polysta/assets/{id}/revisions`

*Revisions* — operation `publicAssetsV1_Revisions` — verified

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `assetId` | string (uuid) |
| `number` | integer |
| `hash` | string |
| `size` | integer |
| `fileUrl` | string |
| `previewUrl` | string |
| `bounds` | object |
| `bounds.min` | array<number> |
| `bounds.max` | array<number> |
| `import` | null |
| `requires` | object |
| `requires.runtime` | integer |
| `requires.scriptApi` | integer |
| `notes` | null |
| `manifestUrl` | string |
| `created` | string (date-time) |
| `createdBy` | string |

Response DTO in the portal client: `k$3`.

## `GET /v1/public/polysta/assets/{id}/revisions/{number}`

*Revision* — operation `publicAssetsV1_Revision` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `number` | path |

Response DTO in the portal client: `Pe$3`.
