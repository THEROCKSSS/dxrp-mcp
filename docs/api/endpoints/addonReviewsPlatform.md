# Addon (reviews platform)

`addonReviewsPlatform` — 2 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/platform/addon-reviews`

*Get all addon (reviews platform)* — operation `addonReviewsPlatformV1_GetAll` — 403 (scope denied)

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |

Response DTO in the portal client: `ne$4`.

## `DELETE /v1/platform/addon-reviews/{id}`

*Remove* — operation `addonReviewsPlatformV1_Remove` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
