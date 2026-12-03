# Backups

`backups` — 6 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/backups`

*Get backups backups* — operation `backupsV1_GetBackups` — verified

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `created` | string (date-time) |
| `sizeBytes` | integer |
| `totalBalance` | integer |
| `note` | null |
| `isFavorite` | boolean |

Response DTO in the portal client: `K$4`.

## `POST /v1/backups`

*Perform backup* — operation `backupsV1_PerformBackup` — unprobed

Response DTO in the portal client: `K$4`.

## `DELETE /v1/backups/{id}`

*Delete backups* — operation `backupsV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `PATCH /v1/backups/{id}`

*Update backups* — operation `backupsV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `K$4`.

## `GET /v1/backups/{id}/download`

*Get download url* — operation `backupsV1_GetDownloadUrl` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `title` | string |
| `status` | integer |
| `detail` | string |
| `instance` | string |
| `traceId` | string |

## `POST /v1/backups/{id}/restore`

*Restore* — operation `backupsV1_Restore` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
