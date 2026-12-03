# Entitlements (platform)

`entitlementsPlatform` — 3 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/platform/entitlements`

*Get all entitlements (platform)* — operation `entitlementsPlatformV1_GetAll` — 403 (scope denied)

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |

Response DTO in the portal client: `_$3`.

## `POST /v1/platform/entitlements`

*Grant* — operation `entitlementsPlatformV1_Grant` — unprobed

Request body: JSON object.

Response DTO in the portal client: `T$4`.

## `DELETE /v1/platform/entitlements/{id}`

*Revoke* — operation `entitlementsPlatformV1_Revoke` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
