# Roadmap

Four phases. Each one is usable on its own; nothing later is required to get
value from what came before.

## Phase 0 — API reference (this PR)

- [x] Extract every operation from the portal's generated client
  (`tools/extract_from_portal.py`) — 333 operations, 263 paths, 321 DTOs
- [x] Probe the live API and record response shapes (`tools/probe_api.py`)
- [x] Generate `spec/openapi.yaml` and `docs/api/endpoints/*.md`
- [x] Document auth, tenancy, scopes, errors and the Cloudflare gotcha
- [x] Write the MCP server and Discord bot designs

Outstanding in this phase:

- [ ] Probe the operations that need an id the current tenant does not have
  (maps, backups, media, polysta, some admin routes) — marked `unprobed` in the
  endpoint pages
- [ ] Recover field *types* for DTOs whose types the JS bundle erases — the
  probe records them from live values, the rest read `unknown`
- [ ] Add a CI job that regenerates the inventory weekly and fails when the
  bundle hash changes, so a portal release opens a PR instead of rotting the docs

## Phase 1 — typed client + read-only MCP server

- [ ] `src/client` — generated from `spec/openapi.yaml`: one function per
  operation, token-bucket rate limiter, jittered retry, typed errors
- [ ] `src/mcp` — stdio server exposing the Phase 1 read tools
  (`dxrp_players_online` first, because that is the question that started this)
- [ ] Scope-aware tool exposure from `GET /v1/identity/me`
- [ ] Resources: `dxrp://openapi`, `dxrp://players/online`, `dxrp://server/{id}/status`
- [ ] Prompts: `who_is_online`, `investigate_player`
- [ ] Contract tests against `spec/probes.json`; live smoke test behind `DXRP_LIVE=1`

**Done when:** an agent answers "what players are on?" with a real roster, and a
tool the key cannot use never appears in the tool list.

## Phase 2 — moderation tools

- [ ] Write path with `confirm` gating and a dry-run mode
- [ ] Sanctions: issue, expire, flags
- [ ] Player notes, balance, level
- [ ] Rank assignment
- [ ] Every write returns the API `traceId` and writes an append-only local
  audit line

**Done when:** a moderation action can be performed by an agent and traced back
to one API response.

## Phase 3 — Discord bot

- [ ] `/online`, `/server`, `/player`, `/leaderboard`
- [ ] Operator panel: restart, broadcast
- [ ] Sanctions builder + audit tail
- [ ] Balance/level/rank writes with the two-step confirmation

Design: [docs/plan/discord-bot.md](docs/plan/discord-bot.md).

## Phase 4 — operations surface

- [ ] Server snapshots, gamemode apply, world control
- [ ] Scheduled broadcast/restart windows
- [ ] Alerting: sanction spikes, server down, staff-action digest

## Deliberately out of scope

- Backup **restore** and API-key management as agent tools — portal-only.
- Cross-tenant administration. One key, one tenant.
- Anything that writes without a human-confirmable confirmation step.
