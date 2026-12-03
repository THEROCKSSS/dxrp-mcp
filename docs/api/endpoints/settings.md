# Settings

`settings` — 4 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `GET /v1/settings/network`

*Get settings* — operation `settingsV1_Get` — verified

| Field | Type |
|---|---|
| `tenantName` | string |
| `tenantIdentifier` | string |
| `canChangeIdentifier` | boolean |
| `description` | null |
| `thumbnailUrl` | null |
| `discordInviteCode` | null |
| `discordModLogWebhookUrl` | null |
| `discordMediaWebhookUrl` | null |
| `discordLogWebhookUrl` | null |
| `allowedReturnUrlHosts` | array<unknown> |

Response DTO in the portal client: `W$4`.

## `PUT /v1/settings/network`

*Update settings* — operation `settingsV1_Update` — unprobed

Request body: JSON object.

## `DELETE /v1/settings/network/branding/thumbnail`

*Delete thumbnail settings* — operation `settingsV1_DeleteThumbnail` — unprobed

Response DTO in the portal client: `W$4`.

## `POST /v1/settings/network/branding/thumbnail`

*Upload thumbnail* — operation `settingsV1_UploadThumbnail` — unprobed

Response DTO in the portal client: `W$4`.
