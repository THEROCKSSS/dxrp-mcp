# Config

`config` — 2 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/config/manifest`

*Get manifest config* — operation `configV1_GetManifest` — verified

| Parameter | In |
|---|---|
| `configIdentifier` | query |

| Field | Type |
|---|---|
| `configIdentifier` | integer |
| `defaultConfig` | string |
| `fields` | array<object> |
| `fields[].name` | string |
| `fields[].label` | string |
| `fields[].description` | null |
| `fields[].group` | string |
| `fields[].type` | string |
| `fields[].nullable` | boolean |
| `fields[].min` | number |
| `fields[].max` | number |
| `fields[].step` | number |
| `fields[].options` | null |
| `fields[].item` | null |
| `fields[].fields` | null |

Response DTO in the portal client: `re$2`.

## `GET /v1/config/manifests`

*Get manifests config* — operation `configV1_GetManifests` — verified

| Field | Type |
|---|---|
| `configIdentifier` | integer |
| `defaultConfig` | string |
| `fields` | array<object> |
| `fields[].name` | string |
| `fields[].label` | string |
| `fields[].description` | null |
| `fields[].group` | string |
| `fields[].type` | string |
| `fields[].nullable` | boolean |
| `fields[].min` | number |
| `fields[].max` | number |
| `fields[].step` | number |
| `fields[].options` | null |
| `fields[].item` | null |
| `fields[].fields` | null |

Response DTO in the portal client: `re$2`.
