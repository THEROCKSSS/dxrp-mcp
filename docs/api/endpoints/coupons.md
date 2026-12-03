# Coupons

`coupons` — 4 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/coupons`

*Get all coupons* — operation `couponsV1_GetAll` — verified

Response DTO in the portal client: `H$4`.

## `POST /v1/coupons`

*Create coupons* — operation `couponsV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `H$4`.

## `DELETE /v1/coupons/{id}`

*Delete coupons* — operation `couponsV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `PUT /v1/coupons/{id}`

*Update coupons* — operation `couponsV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `H$4`.
