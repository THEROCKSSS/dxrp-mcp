# Logs

`logs` — 6 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/audit/entity-actions`

*Get entity logs2* — operation `logsV1_GetEntityLogs2` — verified

| Parameter | In |
|---|---|
| `filterPlayerId` | query |
| `filterAction` | query |
| `filterEntityId` | query |
| `excludeActions` | query |
| `filterActions` | query |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].timestamp` | string (date-time) |
| `items[].playerId` | null |
| `items[].userId` | string |
| `items[].action` | string |
| `items[].entityName` | string |
| `items[].entityId` | string (uuid) |
| `items[].description` | string |
| `items[].additionalData` | null |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `O$2`.

## `GET /v1/audit/events`

*Get all logs2* — operation `logsV1_GetAllLogs2` — verified

| Parameter | In |
|---|---|
| `filterPlayerId` | query |
| `filterAction` | query |
| `filterEntityId` | query |
| `excludeActions` | query |
| `filterActions` | query |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].timestamp` | string (date-time) |
| `items[].playerId` | null |
| `items[].userId` | string |
| `items[].action` | string |
| `items[].entityName` | string |
| `items[].entityId` | string (uuid) |
| `items[].description` | string |
| `items[].additionalData` | null |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `O$2`.

## `GET /v1/audit/server-logs`

*Get server logs2* — operation `logsV1_GetServerLogs2` — verified

| Parameter | In |
|---|---|
| `filterPlayerId` | query |
| `filterAction` | query |
| `filterEntityId` | query |
| `excludeActions` | query |
| `filterActions` | query |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].timestamp` | string (date-time) |
| `items[].playerId` | null |
| `items[].userId` | null |
| `items[].action` | string |
| `items[].entityName` | string |
| `items[].entityId` | string (uuid) |
| `items[].description` | string |
| `items[].additionalData` | null |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `O$2`.

## `GET /v1/logs/entity-logs`

*Get entity logs* — operation `logsV1_GetEntityLogs` — verified

| Parameter | In |
|---|---|
| `filterPlayerId` | query |
| `filterAction` | query |
| `filterEntityId` | query |
| `excludeActions` | query |
| `filterActions` | query |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].timestamp` | string (date-time) |
| `items[].playerId` | null |
| `items[].userId` | string |
| `items[].action` | string |
| `items[].entityName` | string |
| `items[].entityId` | string (uuid) |
| `items[].description` | string |
| `items[].additionalData` | null |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `O$2`.

## `GET /v1/logs/events`

*Get all logs* — operation `logsV1_GetAllLogs` — verified

| Parameter | In |
|---|---|
| `filterPlayerId` | query |
| `filterAction` | query |
| `filterEntityId` | query |
| `excludeActions` | query |
| `filterActions` | query |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].timestamp` | string (date-time) |
| `items[].playerId` | null |
| `items[].userId` | string |
| `items[].action` | string |
| `items[].entityName` | string |
| `items[].entityId` | string (uuid) |
| `items[].description` | string |
| `items[].additionalData` | null |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `O$2`.

## `GET /v1/logs/server-logs`

*Get server logs* — operation `logsV1_GetServerLogs` — verified

| Parameter | In |
|---|---|
| `filterPlayerId` | query |
| `filterAction` | query |
| `filterEntityId` | query |
| `excludeActions` | query |
| `filterActions` | query |
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `items` | array<object> |
| `items[].timestamp` | string (date-time) |
| `items[].playerId` | null |
| `items[].userId` | null |
| `items[].action` | string |
| `items[].entityName` | string |
| `items[].entityId` | string (uuid) |
| `items[].description` | string |
| `items[].additionalData` | null |
| `pageNumber` | integer |
| `pageSize` | integer |
| `totalPages` | integer |
| `totalCount` | integer |
| `hasPreviousPage` | boolean |
| `hasNextPage` | boolean |

Response DTO in the portal client: `O$2`.
