# Products

`products` — 7 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/products`

*Get all products* — operation `productsV1_GetAll` — verified

Response DTO in the portal client: `R$3`.

## `POST /v1/products`

*Create products* — operation `productsV1_Create` — unprobed

Request body: JSON object.

Response DTO in the portal client: `R$3`.

## `POST /v1/products/grant`

*Manual grant* — operation `productsV1_ManualGrant` — unprobed

Request body: JSON object.

Response DTO in the portal client: `T$4`.

## `DELETE /v1/products/{id}`

*Delete products* — operation `productsV1_Delete` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

## `PUT /v1/products/{id}`

*Update products* — operation `productsV1_Update` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Request body: JSON object.

Response DTO in the portal client: `R$3`.

## `DELETE /v1/products/{id}/image`

*Delete image products* — operation `productsV1_DeleteImage` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `R$3`.

## `POST /v1/products/{id}/image`

*Upload image* — operation `productsV1_UploadImage` — unprobed

| Parameter | In |
|---|---|
| `id` | path |

Response DTO in the portal client: `R$3`.
