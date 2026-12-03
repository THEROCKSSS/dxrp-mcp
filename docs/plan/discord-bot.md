# Discord bot design

A private, in-house bot for one DXRP network. Same client as the MCP server —
this bot is the reason the client exists as a separate layer.

Two faces, deliberately separated:

- **Player features** — anyone in the guild can use them, no DXRP scope beyond
  read.
- **Operator features** — gated by a Discord role map *and* the API key's own
  scopes. A button that exists but the key cannot execute is a bug.

## Player features

| Surface | What it does | API |
|---|---|---|
| `/online` | "Who is on right now" — server-grouped list, player count, uptime | `GET /v1/players?onlineOnly=true`, `GET /v1/servers` |
| `/player <name\|steamid>` | Profile card: rank, playtime, balance-if-public, sanctions summary, alts | `GET /v1/players/{id}`, `GET /v1/players/alt` |
| `/server` | Status board: name, map, players, uptime | `GET /v1/servers` |
| `/leaderboard` | Top by playtime / balance / level | `GET /v1/public/leaderboard?tenantId=&stat=&activeOnly=` |
| Button: **Refresh** | Re-renders the card with a fresh read (ephemeral) | same as source command |
| Button: **My alts** | The caller's own linked-account view | `players/alt` |
| `/link` | Connect a Discord account to a Steam id (bot-local table, no DXRP write) | — |

Player replies are **ephemeral** by default; nothing about a player's balance or
sanctions lands in a public channel by accident.

## Operator features

An operator panel: one ephemeral embed per server, with buttons.

| Button | Action | Scope |
|---|---|---|
| **Restart** | Restart the server, confirm twice, announce result | `servers.edit` |
| **Broadcast** | Post a message into the game server | `servers.edit` |
| **Snapshot** | Take a snapshot before a risky change | `snapshots.manage` |
| **Sanctions** | Open a sanction builder (type, reason, duration, modifiers) | `sanctions.issue` |
| **Pardon** | Expire one sanction by id | `sanctions.pardon` |
| **Notes** | Append a staff note to a player | `player.notes.manage` |
| **Set balance / level** | Numeric modal, audit-logged | player edit |
| **Assign rank** | Rank picker from `/v1/ranks` | `ranks.assign` |
| **Audit tail** | Last N audit events, filterable by player/action | `audit.view` |

Rules that are not negotiable:

1. **Two-step for anything destructive.** Restart, sanction, balance and rank
   changes all require a confirm click on a second ephemeral message.
2. **Every write is announced** in an operator channel with who/what/when and
   the API `traceId` — the bot's own audit trail, independent of DXRP's.
3. **Discord role ≠ authority.** The role map decides who *sees* a button; the
   API key's scope decides whether it *works*. Mismatches are logged at startup.
4. **No DMs for moderation.** Staff actions happen in the operator channel so
   they are reviewable.

## Permission model

```yaml
guilds:
  "<guild-id>":
    tenant: "<tenant uuid>"
    operator_role: "DXRP Staff"
    admin_role: "DXRP Admin"
    channels:
      status: "#dxrp-status"
      audit: "#dxrp-audit"
      operator: "#dxrp-operator"
```

- One bot can serve several guilds, each bound to one tenant.
- Role → capability is a static map in config; capability → API call is the same
  scope map the MCP server uses.
- A guild with no `operator_role` gets player features only.

## Slash commands vs buttons

Slash commands for anything a player types; buttons and select menus for
operator work, because they are discoverable, hard to typo, and can carry state
(the selected server, the selected player) without the operator retyping ids.

A dedicated route per entity is not a Discord concern, but the same rule
applies to any web surface added later: `/player/<id>` as a real page, not a
modal-only view.

## Delivery order

| Phase | Ships |
|---|---|
| 1 | `/online`, `/server`, `/player` — read-only, player-facing |
| 2 | Operator panel with Restart and Broadcast (the two most-wanted) |
| 3 | Sanctions builder + audit tail |
| 4 | Balance/level/rank writes, with the full confirmation flow |

Phases 1 and 2 need nothing beyond the Phase 1 MCP client plus `servers.edit`.
Phases 3 and 4 need the client's write path and the confirmation machinery,
which is why they come after the MCP write tools exist.

## Reuse from the MCP layer

The bot does **not** call the MCP server. It imports the same client library:

```
@dxrp/client   ← generated from spec/openapi.yaml, rate-limited, scope-aware
    ├── mcp server
    └── discord bot
```

One place to fix a pagination bug, one place to honour `Retry-After`, one place
that knows the tenant header.
