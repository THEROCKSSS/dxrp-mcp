# Tenants

`tenants` — 2 operations.

**verified** = a live probe answered `200` with this tenant's key; **denied/error** = the route exists and answered with an error (the number is the status the probe got); **unprobed** = no id was available to call it. Field types come from live values, so `null` means the field was null in the sample — the DTO says it exists, not that it is always null.

## `POST /v1/tenants`

*Create tenants* — operation `tenantsV1_Create` — unprobed

Request body: JSON object.

## `POST /v1/tenants/members/invite`

*Invite member* — operation `tenantsV1_InviteMember` — unprobed

Request body: JSON object.
