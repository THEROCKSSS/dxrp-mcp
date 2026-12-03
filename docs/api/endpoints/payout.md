# Payout

`payout` — 4 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/payout`

*Get my payouts* — operation `payoutV1_GetMyPayouts` — 400 (bad request for the probed id)

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `title` | string |
| `status` | integer |
| `detail` | string |
| `instance` | string |
| `traceId` | string |
| `errors` | array<string> |

Response DTO in the portal client: `Q$6`.

## `GET /v1/payout/earnings`

*Get earnings payout* — operation `payoutV1_GetEarnings` — 400 (bad request for the probed id)

| Field | Type |
|---|---|
| `title` | string |
| `status` | integer |
| `detail` | string |
| `instance` | string |
| `traceId` | string |
| `errors` | array<string> |

Response DTO in the portal client: `bi$2`.

## `GET /v1/payout/ledger`

*Get ledger payout* — operation `payoutV1_GetLedger` — 400 (bad request for the probed id)

| Parameter | In |
|---|---|
| `pageIndex` | query |
| `pageSize` | query |

| Field | Type |
|---|---|
| `title` | string |
| `status` | integer |
| `detail` | string |
| `instance` | string |
| `traceId` | string |
| `errors` | array<string> |

Response DTO in the portal client: `yi$2`.

## `POST /v1/payout/request`

*Request payout* — operation `payoutV1_RequestPayout` — unprobed

Request body: JSON object.

Response DTO in the portal client: `ye$3`.
