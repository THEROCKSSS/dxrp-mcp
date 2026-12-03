# Billing

`billing` — 5 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `POST /v1/billing/addons/{addonId}/purchase`

*Purchase addon* — operation `billingV1_PurchaseAddon` — unprobed

| Parameter | In |
|---|---|
| `addonId` | path |

Request body: JSON object.

Response DTO in the portal client: `Te$3`.

## `POST /v1/billing/checkout`

*Create checkout billing* — operation `billingV1_CreateCheckout` — unprobed

Request body: JSON object.

Response DTO in the portal client: `Te$3`.

## `GET /v1/billing/checkout/preview`

*Preview coupon* — operation `billingV1_PreviewCoupon` — 400 (bad request for the probed id)

| Parameter | In |
|---|---|
| `targetType` | query |
| `targetId` | query |
| `couponCode` | query |

| Field | Type |
|---|---|
| `type` | string |
| `title` | string |
| `status` | integer |
| `errors` | object |
| `errors.couponCode` | array<string> |
| `traceId` | string |

Response DTO in the portal client: `fi$3`.

## `GET /v1/billing/payment-user`

*Get payment user* — operation `billingV1_GetPaymentUser` — verified

| Field | Type |
|---|---|
| `steamId` | null |
| `effectiveAddonPlatformCutPercent` | integer |
| `effectiveStorePlatformCutPercent` | integer |

Response DTO in the portal client: `pi$2`.

## `PUT /v1/billing/payment-user`

*Set payment user* — operation `billingV1_SetPaymentUser` — unprobed

Request body: JSON object.
