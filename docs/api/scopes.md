# Permission scopes

A key carries a set of scopes. Every operation needs the matching scope; a
missing one answers `403`. Grant the minimum a consumer needs — the `*`
wildcard exists but belongs only on a fully trusted internal tool.

## Wildcard

| Scope | Meaning |
|---|---|
| `*` | Everything. Overrides the individual scopes below. Never give it to a third-party integration. |

## Scopes and what they gate

Endpoint groups below are the tags in [`endpoints/`](endpoints/README.md). The
mapping is by name and by the portal's own permission checks; where a scope
gates more than one group it is listed against each.

| Scope | Gates | Notes |
|---|---|---|
| `portal.access` | Portal/identity config | Identity, config, notifications, feedback, media and dashboard; two notification reads are session-only |
| `servers.view` | `servers` reads | Server list, status, per-server detail |
| `servers.edit` | `servers` writes | Restart, broadcast, snapshot, world, token |
| `ranks.view` | `ranks` reads | Rank list, permission catalogue |
| `ranks.edit` | `ranks` writes | Rank CRUD |
| `maps.view` | `maps` reads | Map list, preview mesh status |
| `maps.edit` | `maps` writes | Map CRUD, mesh generation |
| `rulesets.view` | `rulesets` reads | |
| `rulesets.edit` | `rulesets` writes | |
| `factions.view` | `factions` reads | List, stats, stale, transactions |
| `sanctions.view` | `sanctions` reads | Sanctions by player |
| `sanctions.issue` | `POST /v1/sanctions/player/{playerId}` | Issue a sanction |
| `sanctions.pardon` | `DELETE /v1/sanctions/{id}`, expire | Pardon / expire |
| `audit.view` | `audit`, `logs` | Audit events, entity logs, server logs |
| `network.settings.edit` | `settings` | Network branding and settings |
| `announcements.edit` | `dashboard/announcements`, `public/announcements` | |
| `items.view` | `items` reads | Item catalogue, owners, images |
| `items.manage` | `items` writes, `inventories` | Grant, take, bulk, products |
| `addons.view` | `addons` reads | |
| `addons.edit` | `addons` writes | Revisions, publish, screenshots |
| `gamemodes.view` | `gamemodes` reads | |
| `gamemodes.edit` | `gamemodes` writes | Apply, upgrade preview |
| `snapshots.manage` | `servers/{id}/snapshot` | |
| `players.view` | `GET /v1/players` | Player list and search |
| `players.view_incognito` | Player list | Includes players hidden from normal staff |
| `player.view` | `GET /v1/players/{id}` | Single profile |
| `player.alts.view` | `players/alt` | Alt-account detection |
| `player.notes.manage` | `POST /v1/players/{id}/notes` | |
| `ranks.assign` | `POST /v1/ranks/assign/{playerId}` | |
| `store.manage` | `store`, `products` | Storefront and product CRUD |
| `backups.manage` | `backups` | List, download, restore |
| `apikeys.manage` | `apikeys`, `platform/apikeys` | Mint, revoke, inspect usage |

## Reading scopes in practice

An API key's effective permissions are reported by the API itself:

```http
GET /v1/identity/me
{"roles":["<tenant>:rank:apikey"],"tenantPermissions":{…},"tenantFeatures":{…}}
```

`tenantPermissions` is the authoritative answer for "can this key do X" — the
scope list on the key is what was granted, and the identity endpoint is what
the server believes is in force. When the two disagree, trust the identity
endpoint.

## Practical minimums

| Consumer | Scopes |
|---|---|
| MCP server, read-only assistant | `players.view`, `player.view`, `servers.view`, `ranks.view`, `audit.view` |
| MCP server, moderation | the above + `sanctions.view`, `sanctions.issue`, `sanctions.pardon`, `player.notes.manage` |
| Discord bot, player features | `players.view`, `player.view`, `player.alts.view` |
| Discord bot, operator features | moderation set + `servers.edit` for restart/broadcast |
| Backup tooling | `backups.manage` only |
