# Core (tenants)

`coreTenants` — 6 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/identity/core-tenants`

*List memberships core (tenants)* — operation `coreTenantsV1_ListMemberships` — 401 (auth rejected)

Response DTO in the portal client: `L$6`.

## `POST /v1/identity/core-tenants`

*Create core (tenants)* — operation `coreTenantsV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `L$6`.

## `GET /v1/identity/core-tenants/{tenantId}/invites`

*List invites core (tenants)* — operation `coreTenantsV1_ListInvites` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `tenantId` | path |
| `page` | query |

Response DTO in the portal client: `qe$5`.

## `POST /v1/identity/core-tenants/{tenantId}/invites`

*Create invite core (tenants)* — operation `coreTenantsV1_CreateInvite` — unprobed

| Parameter | In |
|---|---|
| `tenantId` | path |

Request body: JSON object.

Response DTO in the portal client: `Ee$5`.

## `POST /v1/identity/core-tenants/{tenantId}/invites/accept`

*Redeem invite* — operation `coreTenantsV1_RedeemInvite` — unprobed

| Parameter | In |
|---|---|
| `tenantId` | path |

Request body: JSON object.

Response DTO in the portal client: `L$6`.

## `DELETE /v1/identity/core-tenants/{tenantId}/invites/{inviteId}`

*Revoke invite* — operation `coreTenantsV1_RevokeInvite` — unprobed

| Parameter | In |
|---|---|
| `tenantId` | path |
| `inviteId` | path |
