# Asset (revisions)

`assetRevisions` — 6 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/polysta/assets/{id}/revisions`

*List asset (revisions)* — operation `assetRevisionsV1_List` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `k$3`.

## `POST /v1/polysta/assets/{id}/revisions`

*Add* — operation `assetRevisionsV1_Add` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `k$3`.

## `GET /v1/polysta/assets/{id}/revisions/{number}`

*Get asset (revisions)* — operation `assetRevisionsV1_Get` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `number` | path |

Response DTO in the portal client: `Pe$3`.

## `PUT /v1/polysta/assets/{id}/revisions/{number}/bounds`

*Set bounds asset (revisions)* — operation `assetRevisionsV1_SetBounds` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `number` | path |

Request body: JSON object.

Response DTO in the portal client: `k$3`.

## `PUT /v1/polysta/assets/{id}/revisions/{number}/preview`

*Set preview asset (revisions)* — operation `assetRevisionsV1_SetPreview` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `number` | path |

Response DTO in the portal client: `k$3`.

## `POST /v1/polysta/assets/{id}/revisions/{number}/restore`

*Restore* — operation `assetRevisionsV1_Restore` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `number` | path |

Response DTO in the portal client: `k$3`.
