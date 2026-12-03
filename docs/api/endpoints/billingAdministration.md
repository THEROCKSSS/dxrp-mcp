# Billing (administration)

`billingAdministration` — 7 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/administration/billing/ledger`

*Get ledger billing (administration)* — operation `billingAdministrationV1_GetLedger` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `playerId` | query |
| `entitlementId` | query |
| `type` | query |
| `pageIndex` | query |
| `pageSize` | query |
| `module` | query |

Response DTO in the portal client: `be$3`.

## `POST /v1/administration/billing/ledger/adjustments`

*Add manual adjustment* — operation `billingAdministrationV1_AddManualAdjustment` — unprobed

| Parameter | In |
|---|---|
| `module` | query |

Request body: JSON object.

## `POST /v1/administration/billing/ledger/{id}/set-available`

*Set ledger entry available* — operation `billingAdministrationV1_SetLedgerEntryAvailable` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/administration/billing/payouts`

*Get all payouts* — operation `billingAdministrationV1_GetAllPayouts` — 401 (auth rejected)

| Parameter | In |
|---|---|
| `status` | query |
| `pageIndex` | query |
| `pageSize` | query |
| `module` | query |

Response DTO in the portal client: `Q$6`.

## `POST /v1/administration/billing/payouts/{payoutRequestId}/approve`

*Approve payout* — operation `billingAdministrationV1_ApprovePayout` — unprobed

| Parameter | In |
|---|---|
| `payoutRequestId` | path |

Request body: JSON object.

## `POST /v1/administration/billing/payouts/{payoutRequestId}/mark-paid`

*Mark payout paid* — operation `billingAdministrationV1_MarkPayoutPaid` — unprobed

| Parameter | In |
|---|---|
| `payoutRequestId` | path |

Request body: JSON object.

## `POST /v1/administration/billing/payouts/{payoutRequestId}/reject`

*Reject payout* — operation `billingAdministrationV1_RejectPayout` — unprobed

| Parameter | In |
|---|---|
| `payoutRequestId` | path |

Request body: JSON object.
