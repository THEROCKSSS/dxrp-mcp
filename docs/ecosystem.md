# The DXRP ecosystem: official docs, the addon SDK, and this MCP server

`dxrp-mcp` covers the **backend API** (portal data and operations). The official
[`dxura/dxrp`](https://github.com/dxura/dxrp) repository covers the **game side**: the s&box addon SDK,
its documentation, and the Claude skills that teach an agent to build content for it. They are
complementary surfaces, not competitors.

This page records what the official repo contains, which conventions are worth borrowing, and where
an MCP user should look first.

## What `dxura/dxrp` ships

| Path | What it is |
|---|---|
| `docs/` | The published documentation tree (`https://dxrp.net/docs`), indexed by `docs/manifest.json` |
| `docs/api/api-documentation.md` | The API getting-started page: key creation, two headers, 10/10 rate limit, 32 scopes, error codes |
| `sdk/` | A working s&box addon project: `Code/Example/`, `Assets/example.dxaddon`, a testbed scene |
| `sdk/.claude/skills/dxrp-content/` | How to build entities, equipment, systems, fixtures, phone apps, commands and tab pages |
| `sdk/.claude/skills/dxrp-docs/` | How an agent should look up the official docs instead of guessing |
| `sdk/.claude/skills/dxrp-dxaddon/` | The `.dxaddon` JSON schema, content types, suggestions and validation rules |

## What the three official skills do

- **`dxrp-content`** — a decision table ("want X → build Y → content entry Z"), the reflection-based
  discovery rule, host-authority and prefab conventions, and a **"Done means"** checklist.
- **`dxrp-docs`** — fetch `docs/manifest.json`, map a section + page to
  `https://raw.githubusercontent.com/dxura/dxrp/main/docs/<section>/<page>`, quote the page used,
  and trust the game code when the docs disagree.
- **`dxrp-dxaddon`** — the `.dxaddon` shape, the `Type` → `PrimaryReference` table, the suggestions
  fields that are silently ignored when they do not fit, GUID stability rules, and a **"Check"**
  section.

## What we adopted here

- **Decision tables first.** "Pick the tool" beats a wall of prose for an agent choosing between
  read, write, session-only, and public operations.
- **"Done means" checklists.** Every task ends with observable evidence, not a claim.
- **Docs lookup over invention.** The official repo is the source of truth for addon behaviour; this
  repo is the source of truth for the backend API.
- **Cite the path.** When answering from either corpus, name the file or route used.

## Where to look

| Task | Official source | This repo / MCP |
|---|---|---|
| Build an entity, equipment, system, fixture, app or command | `sdk/.claude/skills/dxrp-content/SKILL.md`; `docs/developers/tutorials/` | — |
| Write or debug a `.dxaddon` | `sdk/.claude/skills/dxrp-dxaddon/SKILL.md`; `docs/developers/creating-addons.md` | — |
| Hooks, config layering, permissions, persistence, networking | `docs/developers/hooks/`, `docs/developers/systems/` | — |
| Publish an addon, content entry or package | `docs/developers/publishing/` | — |
| Read or change portal data (players, servers, ranks, sanctions, items, gamemodes, store) | `docs/api/api-documentation.md` (intro only) | `spec/openapi.yaml`, `docs/api/`, `dxrp_<group>_<operation>` tools |
| Ask an agent to do any of the above | fetch `docs/manifest.json` first | `dxrp://openapi`, `dxrp://catalog`, `--doctor` |

## Known discrepancies (both directions)

- The official API page uses `GET /api/v1/players` in every example. The live route is **`/v1/players`**;
  `/api/v1` answers `404 {"detail":"No such endpoint."}`. The page itself says the full endpoint schema
  is not documented yet — this repo's `spec/openapi.yaml` and `docs/api/endpoints/` fill that gap.
- The official page lists 32 scopes, including both `player.view` and `players.view`; the extracted
  catalog is the authority for which scope actually gates an operation.
- `GET /v1/public/ruleset` answers `404` and `GET /v1/public/gamemode/default` answers `403
  "User does not have access to the specified tenant"` on the TEST tenant. The public surface is not
  uniform per tenant; the manual smoke uses only public tools that are known to answer.

## Next steps this comparison suggests

1. A docs-lookup tool or resource (`dxrp_docs`) that fetches the official `docs/manifest.json` and a
   page on demand, so an MCP client does not need shell access to read the addon docs.
2. Addon-aware prompts: "build an entity", "review this `.dxaddon`", "map a hook to a backend tool".
3. A TEST-tenant key whose `tenantPermissions` map is populated, so the manual smoke can cover scoped
   read tools instead of only the public surface.

Source snapshot: `dxura/dxrp` `main`, inspected 2026-12-08. The repo is all-rights-reserved; this page
summarises and links, and copies no code or assets.
