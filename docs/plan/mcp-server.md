# MCP server design

Goal: an agent can ask **"what players are on?"** and get a real, live answer
from the DXRP network — and then keep going: "who is that player", "what did
they do last night", "ban them", "restart the server".

The MCP server is the reusable layer under everything else. The Discord bot
(see [discord-bot.md](discord-bot.md)) calls the same client, so every endpoint
is written once.

## Layers

```
             ┌─────────────────────────────┐
  MCP client │ tools / resources / prompts │  src/mcp/
             ├─────────────────────────────┤
  Discord    │ client functions, one per   │  src/client/
  bot, CLIs  │ API operation, scope-gated  │
             ├─────────────────────────────┤
             │ transport: fetch + retry    │  src/client/http.ts
             │ auth, tenant, rate limit    │
             └─────────────────────────────┘
                          │
                 https://api.dxrp.net/v1
```

## Client

Generated from [`spec/openapi.yaml`](../../spec/openapi.yaml), not hand-written.
One function per operation, named after the operation id, with the response
DTO shape from the spec. Regenerating after a portal change is a command, not a
migration.

| Concern | Decision |
|---|---|
| Auth | `DXRP_API_KEY` + `DXRP_TENANT` from env; never a tool argument |
| Retry | `429` → honour `Retry-After`; `5xx` → 3 attempts with jitter; never retry a non-idempotent write without an idempotency check |
| Rate limit | A token bucket at 10/10 s shared by every tool in the process, so concurrent tool calls cannot blow the key's budget |
| Cache | TTL per read class: players 30 s, servers 15 s, ranks/maps 5 min, public 60 s. Cache keys include the tenant |
| Pagination | `pageIndex`/`pageSize` wrapped so a tool returns one page plus a `nextPage` cursor, never an unbounded loop |
| Errors | problem+json mapped to a typed error; the MCP tool returns `isError: true` with the `traceId`, never a stack trace |
| Safety | Destructive operations require an explicit `confirm` argument; the server refuses them without it |

## Tools

Naming: `dxrp_<domain>_<action>`. The prefix keeps them sortable in a client's
tool list and makes the scope requirement guessable.

**Phase 1 — read (ship first, nothing destructive)**

| Tool | Operation | Scope |
|---|---|---|
| `dxrp_players_list` | `GET /v1/players` | `players.view` |
| `dxrp_players_online` | `GET /v1/players?onlineOnly=true` | `players.view` |
| `dxrp_player_get` | `GET /v1/players/{id}` (Steam id) | `player.view` |
| `dxrp_player_alts` | `GET /v1/players/alt` | `player.alts.view` |
| `dxrp_servers_list` | `GET /v1/servers` | `servers.view` |
| `dxrp_server_get` | `GET /v1/servers/{id}` | `servers.view` |
| `dxrp_ranks_list` | `GET /v1/ranks` | `ranks.view` |
| `dxrp_ranks_permissions` | `GET /v1/ranks/permissions` | `ranks.view` |
| `dxrp_factions_stats` | `GET /v1/factions/stats` | `factions.view` |
| `dxrp_sanctions_for_player` | `GET /v1/sanctions?playerIdFilter={playerId}` | `sanctions.view` |
| `dxrp_audit_events` | `GET /v1/audit/events` | `audit.view` |
| `dxrp_network_snapshot` | `/v1/dashboard/tenant` + `/v1/public/servers` | `servers.view` |

**Phase 2 — moderation (writes, `confirm` required)**

| Tool | Operation | Scope |
|---|---|---|
| `dxrp_sanction_issue` | `POST /v1/sanctions/player/{playerId}` | `sanctions.issue` |
| `dxrp_sanction_expire` | `POST /v1/sanctions/{id}/expire` | `sanctions.pardon` |
| `dxrp_player_note_add` | `POST /v1/players/{id}/notes` | `player.notes.manage` |
| `dxrp_player_balance_set` | `POST /v1/players/{id}/balance` | `players.edit`-equivalent |
| `dxrp_player_level_set` | `POST /v1/players/{id}/level` | as above |
| `dxrp_rank_assign` | `POST /v1/ranks/assign/{playerId}` | `ranks.assign` |

**Phase 3 — operations (server control)**

`dxrp_server_restart`, `dxrp_server_broadcast`, `dxrp_server_snapshot`,
`dxrp_gamemode_apply` — all `confirm`-gated, all `servers.edit` /
`gamemodes.edit`.

**Never exposed as tools this year:** backup restore, API-key management,
tenant administration, global bans. Those stay portal-only.

## Scope-aware exposure

At startup the server calls `GET /v1/identity/me` and intersects the key's
`tenantPermissions` with each tool's required scope. A tool the key cannot use
is **not listed** — an agent that never sees `dxrp_sanction_issue` cannot
hallucinate a call to it, and the model's tool list stays honest.

The mapping lives in one file (`src/mcp/scopes.ts`) generated from the scope
table in [../api/scopes.md](../api/scopes.md), so a scope change is a diff, not
a hunt.

## Resources and prompts

| Kind | Name | Purpose |
|---|---|---|
| Resource | `dxrp://openapi` | The full OpenAPI document, so an agent can read the whole contract without tool calls |
| Resource | `dxrp://players/online` | Live online-player list, refreshed on read |
| Resource | `dxrp://server/{id}/status` | Per-server status template |
| Prompt | `who_is_online` | Assemble "who is on and what are they doing" from players + servers |
| Prompt | `investigate_player` | Profile + sanctions + audit trail + alts, one narrative |
| Prompt | `moderation_report` | Summarise recent sanctions and their reasons |

## Example: "what players are on?"

```
agent → dxrp_players_online({"limit": 50})
server → GET /v1/players?onlineOnly=true&pageIndex=0&pageSize=50
       → items[] with name, steamId, playTime, lastSeen, rank
agent → "There are 12 players online: …"
```

If the key lacks `players.view`, the tool is absent and the agent says it cannot
read the roster — which is the correct failure, and visible.

## Transport

- **stdio** for local desktop/CLI clients (default).
- **Streamable HTTP** on a loopback port for the Hermes runtime and the Discord
  bot's gateway process.
- No OAuth: the server runs beside the credential, not in front of users.

## Testing

- **Contract tests** against `spec/probes.json` shapes — every tool's response
  is validated against the recorded shape, so a portal change that renames a
  field fails a test instead of an agent.
- **Live smoke test** behind `DXRP_LIVE=1`: one read per tool, asserting
  `200` and the expected top-level keys.
- **Rate-limit test**: 20 parallel tool calls must not exceed the bucket.
- No test ever calls a write endpoint against a production tenant.

## Definition of done for the MCP layer

1. `dxrp_players_online` answers a real roster from a real tenant.
2. Every Phase 1 tool appears only when its scope is present.
3. An agent can complete the `who_is_online` prompt with no ad-hoc shell.
4. `spec/openapi.yaml` regenerates the client with no manual edits.
