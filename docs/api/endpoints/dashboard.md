# Dashboard

`dashboard` — 3 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `PUT /v1/dashboard/announcements`

*Update announcements dashboard* — operation `dashboardV1_UpdateAnnouncements` — unprobed

Request body: JSON object.

## `GET /v1/dashboard/player`

*Get player dashboard* — operation `dashboardV1_GetPlayerDashboard` — 500

| Field | Type |
|---|---|
| `title` | string |
| `status` | integer |
| `detail` | string |
| `instance` | string |
| `traceId` | string |

Response DTO in the portal client: `ti$4`.

## `GET /v1/dashboard/tenant`

*Get tenant dashboard* — operation `dashboardV1_GetTenantDashboard` — verified

| Field | Type |
|---|---|
| `totalPlayers` | integer |
| `totalPlayers24H` | integer |
| `totalOnlinePlayers` | integer |
| `totalBalance` | integer |
| `balanceHistory` | array<integer> |

Response DTO in the portal client: `ei$4`.
