# Media (platform)

`mediaPlatform` — 5 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/platform/media`

*Get all media (platform)* — operation `mediaPlatformV1_GetAll` — 403 (scope denied)

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |
| `search` | query |
| `status` | query |
| `kind` | query |

Response DTO in the portal client: `Er`.

## `DELETE /v1/platform/media/{id}`

*Remove* — operation `mediaPlatformV1_Remove` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/platform/media/{id}/comments`

*Get comments media (platform)* — operation `mediaPlatformV1_GetComments` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `id` | path |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `title` | string |
| `status` | integer |
| `detail` | string |
| `instance` | string |
| `traceId` | string |

Response DTO in the portal client: `Lr$1`.

## `DELETE /v1/platform/media/{id}/comments/{commentId}`

*Remove comment* — operation `mediaPlatformV1_RemoveComment` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `commentId` | path |

## `DELETE /v1/platform/media/{id}/reports`

*Dismiss reports* — operation `mediaPlatformV1_DismissReports` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
