# Accounts (administration)

`accountsAdministration` — 14 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/administration/core/tenants`

*List tenants accounts (administration)* — operation `accountsAdministrationV1_ListTenants` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `search` | query |
| `page` | query |
| `pageSize` | query |

Response DTO in the portal client: `fe$5`.

## `POST /v1/administration/core/tenants`

*Create tenant accounts (administration)* — operation `accountsAdministrationV1_CreateTenant` — unprobed

Request body: JSON object.

Response DTO in the portal client: `pe$2`.

## `DELETE /v1/administration/core/tenants/{id}`

*Delete tenant accounts (administration)* — operation `accountsAdministrationV1_DeleteTenant` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/administration/core/tenants/{id}`

*Get tenant accounts (administration)* — operation `accountsAdministrationV1_GetTenant` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `Ye$4`.

## `PUT /v1/administration/core/tenants/{id}`

*Rename tenant* — operation `accountsAdministrationV1_RenameTenant` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `GET /v1/administration/core/tenants/{id}/available-users`

*List available users* — operation `accountsAdministrationV1_ListAvailableUsers` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `id` | path |
| `search` | query |
| `page` | query |
| `pageSize` | query |

Response DTO in the portal client: `ue$3`.

## `POST /v1/administration/core/tenants/{id}/members/{userId}`

*Add membership* — operation `accountsAdministrationV1_AddMembership` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `userId` | path |

## `PUT /v1/administration/core/tenants/{id}/members/{userId}`

*Set membership accounts (administration)* — operation `accountsAdministrationV1_SetMembership` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `userId` | path |

Request body: JSON object.

## `GET /v1/administration/core/users`

*List users accounts (administration)* — operation `accountsAdministrationV1_ListUsers` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `search` | query |
| `page` | query |
| `pageSize` | query |
| `sort` | query |
| `descending` | query |

Response DTO in the portal client: `ue$3`.

## `GET /v1/administration/core/users/{id}`

*Get user accounts (administration)* — operation `accountsAdministrationV1_GetUser` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `He$3`.

## `PUT /v1/administration/core/users/{id}/administrator`

*Set administrator accounts (administration)* — operation `accountsAdministrationV1_SetAdministrator` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `GET /v1/administration/core/users/{id}/available-tenants`

*List available tenants* — operation `accountsAdministrationV1_ListAvailableTenants` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `id` | path |
| `search` | query |
| `page` | query |
| `pageSize` | query |

Response DTO in the portal client: `fe$5`.

## `POST /v1/administration/core/users/{id}/impersonate`

*Impersonate* — operation `accountsAdministrationV1_Impersonate` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `Y$6`.

## `PUT /v1/administration/core/users/{id}/module-roles/{module}/{role}`

*Set module role* — operation `accountsAdministrationV1_SetModuleRole` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `module` | path |
| `role` | path |

Request body: JSON object.
