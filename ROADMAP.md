# Roadmap

Six phases. Each one is usable on its own; nothing later is required to get
value from what came before.

## Phase 0 — API reference (done)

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

## Phase 1 — typed client + MCP server (implemented)

- [x] `src/dxrp_client` — generated from `spec/inventory.json`: one function per
  operation, token-bucket rate limiter, jittered retry, typed errors
- [x] `src/dxrp_mcp` — stdio server exposing all 333 operations as tools
- [x] Scope-aware tool exposure from `GET /v1/identity/me`
- [x] Resources: `dxrp://catalog`, `dxrp://players/online`, `dxrp://servers`
- [x] Prompts: `who_is_online`, `investigate_player`
- [x] Contract tests against `spec/probes.json`; live smoke test behind `DXRP_LIVE=1`

Still open from the original design:

- [ ] `dxrp://openapi` resource (the whole contract without tool calls)
- [ ] `dxrp://server/{id}/status` resource template
- [ ] `moderation_report` prompt
- [ ] Per-class response cache (players 30 s, servers 15 s, ranks/maps 5 min)

**Done when:** an agent answers "what players are on?" with a real roster, and a
tool the key cannot use never appears in the tool list. Both hold with
`DXRP_LIVE=1` and a real key.

## Phase 2 — moderation tools (write path implemented)

- [x] Write path with `confirm` gating and a dry-run mode
- [x] Sanctions, player notes, balance, level and rank operations exposed as
  generated tools (one per API operation, not curated per action)
- [ ] Every write returns the API `traceId` and writes an append-only local
  audit line — `traceId` is surfaced on errors; the local audit line is not built

**Done when:** a moderation action can be performed by an agent and traced back
to one API response.

## Phase 3 — Discord bot (optional side project)

**Optional.** The MCP server is the primary product. The bot is a convenience
front-end for people who live in Discord; nothing here is required to use the
MCP tools.

- [ ] `/online`, `/server`, `/player`, `/leaderboard`
- [ ] Operator panel: restart, broadcast
- [ ] Sanctions builder + audit tail
- [ ] Balance/level/rank writes with the two-step confirmation

Design: [docs/plan/discord-bot.md](docs/plan/discord-bot.md). Tracked separately
and not part of the v1.0.0 MCP release.

## Phase 4 — operations surface (generic tools available)

- [x] Server, gamemode and world operations exposed as generated tools
- [ ] Scheduled broadcast/restart windows
- [ ] Alerting: sanction spikes, server down, staff-action digest

## Phase 5 — release readiness (current)

- [ ] Package the client and server (`pyproject.toml` build backend, entry point,
  package data) so `uvx` / `pipx` can run it without a checkout
- [ ] Move the server onto the official MCP SDK and support the current protocol
  revision alongside the older handshake clients
- [ ] stdio plus Streamable HTTP transport
- [ ] Read-only default; writes opt-in behind `--allow-writes` plus `confirm`
- [ ] Toolset scoping and a measured listing budget (the full catalog is 301 KB)
- [ ] Hide `session_only` operations from an API-key server
- [ ] `dxrp-mcp doctor` for identity, tenant and scope diagnosis
- [ ] CI: tests, generated-file checks, wheel build, install-and-smoke
- [ ] `AGENTS.md` + generated `CLAUDE.md`, architecture and client install docs
- [ ] Generated SVG diagrams, including a map of all 333 endpoints grouped by tool
  category
- [ ] `v1.0.0` tag, release assets, PyPI package, MCP Registry listing

**Done when:** a stranger installs the server from PyPI, connects it to a client,
and gets a live roster with only a DXRP key and tenant set.

## Deliberately out of scope

- Backup **restore** and API-key management as agent tools — portal-only.
- Cross-tenant administration. One key, one tenant.
- Anything that writes without a human-confirmable confirmation step.
