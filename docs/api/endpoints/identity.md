# Identity

`identity` — 5 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/identity/me`

*Get me identity* — operation `identityV1_GetMe` — verified

| Field | Type |
|---|---|
| `id` | string (uuid) |
| `coreUserId` | null |
| `steamId` | null |
| `isApiKey` | boolean |
| `isSboxUser` | boolean |
| `impersonatedBy` | null |
| `displayName` | null |
| `profile` | null |
| `picture` | null |
| `roles` | array<string> |
| `tenantPermissions` | object |
| `tenantFeatures` | object |

Response DTO in the portal client: `Le$4`.

## `POST /v1/identity/refresh`

*Refresh* — operation `identityV1_Refresh` — unprobed

Response DTO in the portal client: `Y$6`.

## `POST /v1/identity/sign-out`

*Sign out session* — operation `identityV1_SignOutSession` — unprobed

## `POST /v1/identity/steam/verify`

*Verify steam auth* — operation `identityV1_VerifySteamAuth` — unprobed

Request body: JSON object.

Response DTO in the portal client: `Y$6`.

## `GET /v1/identity/tenants`

*Get available tenants* — operation `identityV1_GetAvailableTenants` — verified

Response DTO in the portal client: `Fe$4`.
