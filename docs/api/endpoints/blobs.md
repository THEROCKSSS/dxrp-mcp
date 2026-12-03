# Blobs

`blobs` — 2 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `POST /v1/polysta/blobs/confirm`

*Confirm uploads* — operation `blobsV1_ConfirmUploads` — unprobed

Request body: JSON object.

Response DTO in the portal client: `$t$7`.

## `POST /v1/polysta/blobs/uploads`

*Request uploads* — operation `blobsV1_RequestUploads` — unprobed

Request body: JSON object.

Response DTO in the portal client: `Dt$7`.
