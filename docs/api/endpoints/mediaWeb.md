# Media (web)

`mediaWeb` — 6 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/media/state`

*Get viewer state* — operation `mediaWebV1_GetViewerState` — 403 (scope denied)

| Parameter | In |
|---|---|
| `ids` | query |

Response DTO in the portal client: `Kr$2`.

## `GET /v1/media/{id}/comments`

*Get comments media (web)* — operation `mediaWebV1_GetComments` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `id` | path |
| `before` | query |

| Field | Type |
|---|---|
| `title` | string |
| `status` | integer |
| `detail` | string |
| `instance` | string |
| `traceId` | string |

Response DTO in the portal client: `Wr$2`.

## `POST /v1/media/{id}/comments`

*Add comment* — operation `mediaWebV1_AddComment` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `D$6`.

## `DELETE /v1/media/{id}/comments/{commentId}`

*Delete comment media (web)* — operation `mediaWebV1_DeleteComment` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `commentId` | path |

## `POST /v1/media/{id}/report`

*Report* — operation `mediaWebV1_Report` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `PUT /v1/media/{id}/vote`

*Set vote media (web)* — operation `mediaWebV1_SetVote` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `zr$1`.
