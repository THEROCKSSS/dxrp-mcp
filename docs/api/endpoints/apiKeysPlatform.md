# Api (keys platform)

`apiKeysPlatform` — 4 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/platform/apikeys`

*Get all api (keys platform)* — operation `apiKeysPlatformV1_GetAll` — 403 (scope denied)

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |

Response DTO in the portal client: `ni$4`.

## `DELETE /v1/platform/apikeys/{id}`

*Revoke* — operation `apiKeysPlatformV1_Revoke` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `POST /v1/platform/apikeys/{id}/reset-usage`

*Reset usage* — operation `apiKeysPlatformV1_ResetUsage` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/platform/apikeys/{id}/usage`

*Get usage api (keys platform)* — operation `apiKeysPlatformV1_GetUsage` — 403 (scope denied)

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `oi$3`.
