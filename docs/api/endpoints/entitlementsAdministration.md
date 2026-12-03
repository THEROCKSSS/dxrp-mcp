# Entitlements (administration)

`entitlementsAdministration` — 3 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/administration/entitlements`

*Get all entitlements (administration)* — operation `entitlementsAdministrationV1_GetAll` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |
| `module` | query |

Response DTO in the portal client: `_$3`.

## `POST /v1/administration/entitlements/capabilities`

*Grant capability* — operation `entitlementsAdministrationV1_GrantCapability` — unprobed

Request body: JSON object.

Response DTO in the portal client: `T$4`.

## `DELETE /v1/administration/entitlements/{id}`

*Revoke* — operation `entitlementsAdministrationV1_Revoke` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
