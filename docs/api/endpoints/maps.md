# Maps

`maps` — 8 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/maps`

*Get all maps* — operation `mapsV1_GetAll` — verified

| Parameter | In |
|---|---|
| `includePublic` | query |

Response DTO in the portal client: `cr$1`.

## `POST /v1/maps`

*Create maps* — operation `mapsV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `Oe$3`.

## `DELETE /v1/maps/{id}`

*Delete maps* — operation `mapsV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/maps/{id}`

*Get maps* — operation `mapsV1_Get` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `Oe$3`.

## `PUT /v1/maps/{id}`

*Update maps* — operation `mapsV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

## `GET /v1/maps/{id}/mesh`

*Get mesh maps* — operation `mapsV1_GetMesh` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `hr$1`.

## `POST /v1/maps/{id}/mesh`

*Export mesh* — operation `mapsV1_ExportMesh` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/maps/{id}/mesh/status`

*Get mesh status* — operation `mapsV1_GetMeshStatus` — 404 (not found for the probed id)

| Parameter | In |
|---|---|
| `id` | path |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `traceId` | string |

Response DTO in the portal client: `fr$1`.
