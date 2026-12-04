# v2: Admin-focused Discord bot

**Status: planned, not started.** This is a separate project. The MCP server in
this repository is the API layer; no bot code lives here yet. The bot will be
built in its own repository and will call the same `dxrp_client`/DXRP API.

## Why

Operators currently need the dashboard or the game server for routine work:
checking a player, issuing a sanction, adjusting a balance, answering a ticket.
The bot puts those actions where the staff already are — Discord — with the
permissions, confirmations and audit trail that destructive actions need.

## Identity and operator ranks

- Configure an **operator role** per Discord guild and a permission map from
  Discord role → allowed DXRP actions.
- Map Discord roles to DXRP staff ranks for display and role sync; do not assume
  a Discord role equals a DXRP rank.
- High-impact actions require a second operator confirmation or a configured
  approval channel.
- Record `discord_user_id`, guild, channel, operation, DXRP `traceId` and result
  for every command.

## Player and team ID linking

"Team ID" may mean a Steam ID in the current API. The bot must store an explicit
mapping rather than guessing:

| Method | Flow |
|---|---|
| `/link steamid <id>` | Member pastes a SteamID64; bot validates the format and checks the player through the API before saving. |
| `/link profile <url>` | Parse a Steam community profile URL, resolve it, then confirm. |
| `/link @user <id>` | Staff-only; links another member and writes an audit entry. |
| **Link with Steam** | Steam OpenID button; the returned identity is shown before confirmation. |
| Ticket detection | Detect a SteamID/profile URL in a ticket message and offer a one-click confirm. Never bind silently. |
| Staff import | Import an existing ticket's linked ID after review. |

Store `(guild_id, discord_user_id) → steam_id` with who linked it and when. Show
the linked player card in tickets, sanctions and balance views. A member can
unlink their own identity; staff can correct a mapping with an audit reason.

If "team ID" refers to a DXRP team/faction ID rather than Steam, add a second
link type using the same table; the current API has no ticket/team endpoint, so
the bot owns this mapping.

## Commands and features

### Read

- `/online` — live roster and server status.
- `/player <steamid|@user>` — linked player card, sanctions, balance, rank.
- `/server <id>` — snapshot, world, player count.
- `/leaderboard` — top balances or playtime, with a link to the full view.
- `/ticket info` — linked identity and player context.

### Moderation

- `/sanction ban`, `/sanction global-ban`, `/sanction pardon`, `/sanction expire`.
- Reason and duration modals; confirm button before the write.
- Optional evidence attachment and a mod-log entry.
- Uses `dxrp_sanctions_sanction_player`, `dxrp_sanctions_pardon`,
  `dxrp_sanctions_expire`, `dxrp_playersplatform_global_ban`,
  `dxrp_playersplatform_remove_global_ban`.

### Economy

- `/balance <player>`; `/grant` and `/deduct` with confirmation; `/faction treasury`.
- Uses `dxrp_players_set_balance`, `dxrp_factions_adjust_balance`,
  `dxrp_public_get_top_balances`.
- Every adjustment is written to the bot audit channel with operator, reason and
  `traceId`.

### Discord-native features

- Slash commands, buttons, select menus and modals.
- Ticket threads with linked Steam ID, transcript and close/archive controls.
- Mod log and staff audit channels.
- Scheduled broadcasts and maintenance notices.
- Role menus and optional join/leave role sync.
- Permission checks against the operator map before any write.

## Release slices

| Version | Scope |
|---|---|
| v2.0 | Link identity, operator roles, `/online`, `/player`, `/server`, player cards |
| v2.1 | Sanctions and global bans, audit tail |
| v2.2 | Economy, faction treasury, leaderboard |
| v2.3 | Tickets, Steam-ID context, role sync, scheduled announcements |

Each slice is a separate release with tests, a runbook and a migration note.
Credentials stay in the bot's environment; never in a Discord message, ticket or
command argument.

## Security boundaries

- The bot uses a dedicated DXRP API key with the minimum scopes its operator map
  needs. Read and write keys should be separate where the API permits.
- High-impact writes need explicit confirmation and are rate-limited.
- The bot cannot grant itself Discord permissions; guild admins configure roles.
- Do not expose the API key, tenant UUID or webhook URLs in logs or tickets.
- Ticket transcripts are retained per the guild's policy, not indefinitely.

## Open questions

- Confirm whether "team ID" means SteamID64 or a separate team/faction ID.
- Which guild(s) and operator roles are in the first deployment?
- Should sanctions be mirrored to a Discord mod-log channel, the DXRP audit trail,
  or both?
- Which ticket system is canonical: Discord threads or an existing ticket bot?
