# Addons

`addons` — 23 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/addons`

*Get all addons* — operation `addonsV1_GetAll` — verified

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |
| `search` | query |
| `sort` | query |
| `includeLicensed` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].id` | string (uuid) |
| `items[].name` | string |
| `items[].identifier` | string |
| `items[].description` | string |
| `items[].visibility` | integer |
| `items[].price` | integer |
| `items[].thumbnailUrl` | null |
| `items[].revisionCount` | integer |
| `items[].usageCount` | integer |
| `items[].created` | string (date-time) |
| `items[].lastModified` | string (date-time) |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `Si$2`.

## `POST /v1/addons`

*Create addons* — operation `addonsV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `U$7`.

## `POST /v1/addons/definition/parse`

*Parse definition* — operation `addonsV1_ParseDefinition` — unprobed

Request body: JSON object.

Response DTO in the portal client: `Ji$3`.

## `GET /v1/addons/licensed`

*Get licensed addons* — operation `addonsV1_GetLicensed` — verified

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `name` | string |
| `identifier` | string |
| `description` | string |
| `visibility` | integer |
| `grantingTenantId` | string (uuid) |
| `grantingTenantName` | string |
| `expiresAt` | null |
| `created` | string (date-time) |

Response DTO in the portal client: `vi$2`.

## `POST /v1/addons/{addonId}/claim`

*Claim free addon* — operation `addonsV1_ClaimFreeAddon` — unprobed

| Parameter | In |
|---|---|
| `addonId` | path |

Response DTO in the portal client: `T$4`.

## `GET /v1/addons/{addonId}/entitlements`

*Get entitlements addons* — operation `addonsV1_GetEntitlements` — verified

| Parameter | In |
|---|---|
| `addonId` | path |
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

Response DTO in the portal client: `_$3`.

## `POST /v1/addons/{addonId}/entitlements`

*Grant entitlement* — operation `addonsV1_GrantEntitlement` — unprobed

| Parameter | In |
|---|---|
| `addonId` | path |

Request body: JSON object.

Response DTO in the portal client: `T$4`.

## `GET /v1/addons/{addonId}/reviews`

*Get reviews addons* — operation `addonsV1_GetReviews` — verified

| Parameter | In |
|---|---|
| `addonId` | path |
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

Response DTO in the portal client: `ne$4`.

## `DELETE /v1/addons/{addonId}/reviews/mine`

*Delete own review* — operation `addonsV1_DeleteOwnReview` — unprobed

| Parameter | In |
|---|---|
| `addonId` | path |

## `GET /v1/addons/{addonId}/reviews/mine`

*Get own review* — operation `addonsV1_GetOwnReview` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `addonId` | path |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `se$3`.

## `PUT /v1/addons/{addonId}/reviews/mine`

*Upsert own review* — operation `addonsV1_UpsertOwnReview` — unprobed

| Parameter | In |
|---|---|
| `addonId` | path |

Request body: JSON object.

Response DTO in the portal client: `se$3`.

## `GET /v1/addons/{addonId}/revisions`

*Get revisions addons* — operation `addonsV1_GetRevisions` — verified

| Parameter | In |
|---|---|
| `addonId` | path |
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

Response DTO in the portal client: `ki$2`.

## `POST /v1/addons/{addonId}/revisions`

*Create revision addons* — operation `addonsV1_CreateRevision` — unprobed

| Parameter | In |
|---|---|
| `addonId` | path |

Request body: JSON object.

Response DTO in the portal client: `B$6`.

## `DELETE /v1/addons/{addonId}/revisions/{revisionId}`

*Discard draft* — operation `addonsV1_DiscardDraft` — unprobed

| Parameter | In |
|---|---|
| `addonId` | path |
| `revisionId` | path |

## `PUT /v1/addons/{addonId}/revisions/{revisionId}`

*Update revision draft* — operation `addonsV1_UpdateRevisionDraft` — unprobed

| Parameter | In |
|---|---|
| `addonId` | path |
| `revisionId` | path |

Request body: JSON object.

Response DTO in the portal client: `B$6`.

## `POST /v1/addons/{addonId}/revisions/{revisionId}/publish`

*Publish revision* — operation `addonsV1_PublishRevision` — unprobed

| Parameter | In |
|---|---|
| `addonId` | path |
| `revisionId` | path |

Response DTO in the portal client: `B$6`.

## `DELETE /v1/addons/{id}`

*Delete addons* — operation `addonsV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/addons/{id}`

*Get addons* — operation `addonsV1_Get` — verified

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `name` | string |
| `identifier` | string |
| `networkIdentifier` | string |
| `description` | string |
| `about` | null |
| `visibility` | integer |
| `sboxIdentifier` | null |
| `price` | integer |
| `thumbnailUrl` | null |
| `screenshotUrls` | array<unknown> |
| `videoUrl` | null |
| `usageCount` | integer |
| `revisionCount` | integer |
| `revisions` | array<unknown> |
| `created` | string (date-time) |
| `lastModified` | string (date-time) |

Response DTO in the portal client: `U$7`.

## `PUT /v1/addons/{id}`

*Update addons* — operation `addonsV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `POST /v1/addons/{id}/screenshots`

*Upload screenshots* — operation `addonsV1_UploadScreenshots` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `U$7`.

## `PUT /v1/addons/{id}/screenshots/order`

*Reorder screenshots* — operation `addonsV1_ReorderScreenshots` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `U$7`.

## `DELETE /v1/addons/{id}/screenshots/{index}`

*Delete screenshot addons* — operation `addonsV1_DeleteScreenshot` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `index` | path |

Response DTO in the portal client: `U$7`.

## `POST /v1/addons/{id}/thumbnail`

*Upload thumbnail* — operation `addonsV1_UploadThumbnail` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `U$7`.
