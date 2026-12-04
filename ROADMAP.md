# Roadmap

The MCP server is released and in active development. The next two major versions
are planned here so contributors can see where the project is going; they are not
tagged until their features exist.

## v1.0 — shipped

- [x] Every extracted DXRP operation is one MCP tool: 333 operations, 10 groups.
- [x] Read-only by default; writes opt-in with `--allow-writes` and `confirm=true`.
- [x] stdio and Streamable HTTP; MCP protocol 2026-07-28 and the older handshake.
- [x] PyPI package, MCP Registry entry, portable Hermes plugin, generated SVG maps.
- [x] Self-hosted CI: tests, generated-file checks, wheel build, install-and-smoke.

The public entry points are [PyPI](https://pypi.org/project/dxrp-mcp/), the
[MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.THEROCKSSS/dxrp-mcp),
and this repository.

## v2.0 — Admin Discord bot (planned, not started)

**This is a separate project, not part of the MCP release. No bot code ships in
this repository yet.** The goal is to let operators run a DXRP network from
Discord without opening the dashboard or joining the game server.

### Operator identity and ranks

- Map Discord roles to DXRP staff roles and ranks.
- Gate destructive commands by a configurable operator role, not by Discord
  permissions alone.
- Optional role sync for staff onboarding and offboarding.
- Every command records who ran it, the DXRP response, and the API `traceId`.

### Player / team ID linking

- `/link steamid 7656119…` — paste a SteamID64.
- `/link profile https://steamcommunity.com/profiles/…` — paste a Steam profile URL.
- `/link @user 7656119…` — staff links another member (audited).
- **Link with Steam** button — Steam OpenID flow, then confirm the returned ID.
- Auto-detect a SteamID or profile URL in a ticket message and offer a one-click
  confirmation; never silently bind an identity.
- Store `discord_user_id → steam_id` per tenant and show the linked player in
  tickets, sanctions, balance and audit views.

The current API exposes player, sanction, balance and server operations but no
ticket or team endpoint; the bot owns the Discord/Steam mapping and ticket store.

### Moderation and economy

The API already has the operations; the bot will wrap them in Discord-native
confirmation flows rather than exposing raw API calls:

- `dxrp_playersplatform_global_ban` and `dxrp_playersplatform_remove_global_ban`
- `dxrp_sanctions_sanction_player`, `dxrp_sanctions_pardon`, `dxrp_sanctions_expire`
- `dxrp_players_set_balance`, `dxrp_factions_adjust_balance`, `dxrp_public_get_top_balances`
- Server restart, broadcast and online roster commands
- Two-step confirm buttons, modals for reasons/durations, and an append-only audit tail

### Tickets and Discord features

- Ticket threads/channels with linked Steam ID, player summary and transcript.
- Buttons, select menus and modals for common operator actions.
- Mod log channel, scheduled broadcasts, role menus and join/leave notices.
- Permission checks against the bot's operator map before any write.

### v2 release slices

| Slice | Scope |
|---|---|
| v2.0 | Link identity, operator roles, `/online`, `/player`, `/server`, read-only player cards |
| v2.1 | Sanctions: ban/global ban/unban/pardon/expire, audit tail |
| v2.2 | Economy: balance, grant/deduct, faction treasury, leaderboard |
| v2.3 | Tickets, Steam-ID context, role sync, scheduled announcements |

Detailed plan: [`docs/roadmap/v2-admin-discord.md`](docs/roadmap/v2-admin-discord.md).

## v3.0 — Network operations (planned)

- Scheduled restart/broadcast windows and maintenance notices.
- Alerting for sanction spikes, server outages and staff-action digests.
- Multi-server and multi-tenant operator views with explicit tenant boundaries.
- Approval workflows for high-impact actions.
- Optional dashboard bridge for teams that want both Discord and a web surface.

Detailed plan: [`docs/roadmap/v3-network-operations.md`](docs/roadmap/v3-network-operations.md).

## How releases happen

- v1.x is the MCP server: patch releases for fixes, no breaking tool renames.
- v2.x is the admin Discord bot, released in the slices above.
- v3.x is the operations layer.
- A version is tagged only when its slice is implemented, tested, documented and
  reviewed. The roadmap is a plan, not a promise that a feature ships on a date.

## Deliberately out of scope

- Backup restore and API-key management as agent tools — portal-only.
- Cross-tenant administration. One key, one tenant.
- Any write without a human-confirmable confirmation step.
