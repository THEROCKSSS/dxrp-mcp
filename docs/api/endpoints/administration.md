# Administration

`administration` — 8 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/administration/database/insights`

*Get database insights* — operation `administrationV1_GetDatabaseInsights` — 401 (auth rejected)

Response DTO in the portal client: `ut$5`.

## `GET /v1/administration/health`

*Get health administration* — operation `administrationV1_GetHealth` — 401 (auth rejected)

Response DTO in the portal client: `st$7`.

## `GET /v1/administration/logs`

*Get logs administration* — operation `administrationV1_GetLogs` — 401 (auth rejected)

Response DTO in the portal client: `lt$5`.

## `GET /v1/administration/periodic`

*Get periodic work* — operation `administrationV1_GetPeriodicWork` — 401 (auth rejected)

Response DTO in the portal client: `it$8`.

## `POST /v1/administration/periodic/{name}/run`

*Run periodic work* — operation `administrationV1_RunPeriodicWork` — unprobed

| Parameter | In |
|---|---|
| `name` | path |

Response DTO in the portal client: `nt$7`.

## `GET /v1/administration/runtime`

*Get runtime administration* — operation `administrationV1_GetRuntime` — 401 (auth rejected)

Response DTO in the portal client: `ht$4`.

## `DELETE /v1/administration/traffic`

*Clear traffic* — operation `administrationV1_ClearTraffic` — unprobed

## `GET /v1/administration/traffic`

*Get traffic administration* — operation `administrationV1_GetTraffic` — 401 (auth rejected)

Response DTO in the portal client: `Qe$4`.
