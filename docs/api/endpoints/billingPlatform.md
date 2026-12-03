# Billing (platform)

`billingPlatform` — 8 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `POST /v1/platform/billing/entitlements/{entitlementId}/refund`

*Refund addon purchase* — operation `billingPlatformV1_RefundAddonPurchase` — unprobed

| Parameter | In |
|---|---|
| `entitlementId` | path |

## `GET /v1/platform/billing/ledger`

*Get ledger billing (platform)* — operation `billingPlatformV1_GetLedger` — 403 (scope denied)

| Parameter | In |
|---|---|
| `playerId` | query |
| `entitlementId` | query |
| `type` | query |
| `pageIndex` | query |
| `pageSize` | query |

Response DTO in the portal client: `be$3`.

## `POST /v1/platform/billing/ledger/adjustments`

*Add manual adjustment* — operation `billingPlatformV1_AddManualAdjustment` — unprobed

Request body: JSON object.

## `POST /v1/platform/billing/ledger/{id}/set-available`

*Set ledger entry available* — operation `billingPlatformV1_SetLedgerEntryAvailable` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `GET /v1/platform/billing/payouts`

*Get all payouts* — operation `billingPlatformV1_GetAllPayouts` — 403 (scope denied)

| Parameter | In |
|---|---|
| `status` | query |
| `pageIndex` | query |
| `pageSize` | query |

Response DTO in the portal client: `Q$6`.

## `POST /v1/platform/billing/payouts/{payoutRequestId}/approve`

*Approve payout* — operation `billingPlatformV1_ApprovePayout` — unprobed

| Parameter | In |
|---|---|
| `payoutRequestId` | path |

Request body: JSON object.

## `POST /v1/platform/billing/payouts/{payoutRequestId}/mark-paid`

*Mark payout paid* — operation `billingPlatformV1_MarkPayoutPaid` — unprobed

| Parameter | In |
|---|---|
| `payoutRequestId` | path |

Request body: JSON object.

## `POST /v1/platform/billing/payouts/{payoutRequestId}/reject`

*Reject payout* — operation `billingPlatformV1_RejectPayout` — unprobed

| Parameter | In |
|---|---|
| `payoutRequestId` | path |

Request body: JSON object.
