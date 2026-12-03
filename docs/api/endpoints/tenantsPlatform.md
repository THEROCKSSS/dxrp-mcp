# Tenants (platform)

`tenantsPlatform` — 7 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/platform/tenants`

*Get all tenants (platform)* — operation `tenantsPlatformV1_GetAll` — 403 (scope denied)

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |
| `search` | query |
| `feature` | query |

Response DTO in the portal client: `Zr$2`.

## `GET /v1/platform/tenants/stats`

*Get stats tenants (platform)* — operation `tenantsPlatformV1_GetStats` — 403 (scope denied)

Response DTO in the portal client: `Yr$1`.

## `DELETE /v1/platform/tenants/{tenantId}`

*Delete tenants (platform)* — operation `tenantsPlatformV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `tenantId` | path |

## `PUT /v1/platform/tenants/{tenantId}/addon-platform-cut`

*Set addon platform cut* — operation `tenantsPlatformV1_SetAddonPlatformCut` — unprobed

| Parameter | In |
|---|---|
| `tenantId` | path |

Request body: JSON object.

## `DELETE /v1/platform/tenants/{tenantId}/features/{feature}`

*Revoke feature* — operation `tenantsPlatformV1_RevokeFeature` — unprobed

| Parameter | In |
|---|---|
| `tenantId` | path |
| `feature` | path |

## `POST /v1/platform/tenants/{tenantId}/features/{feature}`

*Grant feature* — operation `tenantsPlatformV1_GrantFeature` — unprobed

| Parameter | In |
|---|---|
| `tenantId` | path |
| `feature` | path |

## `PUT /v1/platform/tenants/{tenantId}/store-platform-cut`

*Set store platform cut* — operation `tenantsPlatformV1_SetStorePlatformCut` — unprobed

| Parameter | In |
|---|---|
| `tenantId` | path |

Request body: JSON object.
