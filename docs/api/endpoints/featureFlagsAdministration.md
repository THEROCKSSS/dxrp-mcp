# Feature (flags administration)

`featureFlagsAdministration` — 2 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/administration/feature-flags`

*Get all feature (flags administration)* — operation `featureFlagsAdministrationV1_GetAll` — 401 (auth rejected)

Response DTO in the portal client: `ve$3`.

## `PUT /v1/administration/feature-flags/{flag}`

*Update feature (flags administration)* — operation `featureFlagsAdministrationV1_Update` — unprobed

| Parameter | In |
|---|---|
| `flag` | path |

Request body: JSON object.

Response DTO in the portal client: `ve$3`.
