# Public (changelog)

`publicChangelog` — 2 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/public/changelog`

*Get changelog public (changelog)* — operation `publicChangelogV1_GetChangelog` — verified

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |
| `project` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].id` | string (uuid) |
| `items[].project` | string |
| `items[].status` | integer |
| `items[].version` | string |
| `items[].title` | string |
| `items[].body` | string |
| `items[].items` | array<object> |
| `items[].publishedAt` | string (date-time) |
| `items[].isNew` | boolean |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `ze$5`.

## `GET /v1/public/version`

*Get latest version* — operation `publicChangelogV1_GetLatestVersion` — verified

| Parameter | In |
|---|---|
| `project` | query |
