# Notifications

`notifications` — 4 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `DELETE /v1/notifications`

*Clear all* — operation `notificationsV1_ClearAll` — unprobed

## `GET /v1/notifications`

*Get notifications* — operation `notificationsV1_Get` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |

Response DTO in the portal client: `De$5`.

## `GET /v1/notifications/count`

*Get count notifications* — operation `notificationsV1_GetCount` — 401 (auth rejected)

## `DELETE /v1/notifications/{id}`

*Dismiss* — operation `notificationsV1_Dismiss` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
