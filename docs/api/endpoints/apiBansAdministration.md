# Api (bans administration)

`apiBansAdministration` — 3 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/administration/traffic/bans`

*Get all api (bans administration)* — operation `apiBansAdministrationV1_GetAll` — 401 (auth rejected)

Response DTO in the portal client: `de$3`.

## `POST /v1/administration/traffic/bans`

*Create api (bans administration)* — operation `apiBansAdministrationV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `de$3`.

## `DELETE /v1/administration/traffic/bans/{id}`

*Remove* — operation `apiBansAdministrationV1_Remove` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `me$2`.
