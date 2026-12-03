# Changelog (administration)

`changelogAdministration` — 7 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/administration/changelog`

*Get all changelog (administration)* — operation `changelogAdministrationV1_GetAll` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `project` | query |

Response DTO in the portal client: `J$5`.

## `POST /v1/administration/changelog`

*Create changelog (administration)* — operation `changelogAdministrationV1_Create` — unprobed

| Parameter | In |
|---|---|
| `project` | query |

Request body: JSON object.

Response DTO in the portal client: `J$5`.

## `GET /v1/administration/changelog/projects`

*Get projects changelog (administration)* — operation `changelogAdministrationV1_GetProjects` — 401 (auth rejected)

Response DTO in the portal client: `vt$6`.

## `GET /v1/administration/changelog/{id}`

*Get changelog (administration)* — operation `changelogAdministrationV1_Get` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `id` | path |
| `project` | query |

Response DTO in the portal client: `J$5`.

## `PUT /v1/administration/changelog/{id}`

*Update changelog (administration)* — operation `changelogAdministrationV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `project` | query |

Request body: JSON object.

Response DTO in the portal client: `J$5`.

## `POST /v1/administration/changelog/{id}/archive`

*Archive* — operation `changelogAdministrationV1_Archive` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `project` | query |

Response DTO in the portal client: `J$5`.

## `POST /v1/administration/changelog/{id}/publish`

*Publish* — operation `changelogAdministrationV1_Publish` — unprobed

| Parameter | In |
|---|---|
| `id` | path |
| `project` | query |

Response DTO in the portal client: `J$5`.
