# DXRP integration notes

**This is a community tool. It is not endorsed by DXRP unless and until DXRP says
so in writing.** The repository is maintained by Owen (`THEROCKSSS`); the API is
DXRP's.

## What it is

`dxrp-mcp` exposes the DXRP network API to MCP clients. Every generated tool maps
one-to-one onto an API operation. It is a client of the public API, not a portal
session and not a game-server plugin.

- 333 operations, ten groups, one tool each.
- Read-only by default: 115 read tools for a typical key.
- Writes are opt-in (`--allow-writes`) and still require `confirm=true`; a
  `dry_run=true` call previews the request without sending it.
- Tools the key cannot use are not listed. The 39 portal-session operations are
  hidden from API-key deployments.
- The key and tenant stay in the environment; the server never logs them.

## Safety defaults DXRP staff can check

| Claim | How to verify |
|---|---|
| No write is sent without confirmation | `uv run pytest tests/test_mcp_server.py -k confirm` |
| Writes are absent by default | `dxrp-mcp --list-tools` never lists a write |
| Session-only routes are hidden | the 39 operations are absent from the default listing |
| No key in the repo | `git grep -nE 'DXRP_API_KEY=[^.]'` (examples only) |
| HTTPS only, no redirects | `src/dxrp_client/_http.py` and its tests |
| Generated catalog is current | `python tools/gen_client.py --check` and the other `--check` commands |

## What was not done

- No write endpoint was probed against production. Write shapes come from the
  portal's generated client.
- No portal-session automation; `session_only` operations are out of scope.
- No claim of DXRP endorsement or maintainership.

## Review copy for DXRP

1. Build the wheel: `uv build`.
2. Run `uvx --from dist/dxrp_mcp-1.0.0-py3-none-any.whl dxrp-mcp --list-tools`
   with no credentials; confirm the read-only catalog.
3. Set a key + tenant and run `dxrp-mcp --doctor`; confirm identity and tenant.
4. Try a read call, e.g. `dxrp_servers_get_all` or `dxrp_ranks_get_all`.
5. Point at `docs/map/index.html` for the full tool surface and
   `docs/api/` for the extracted reference.

## Outreach draft (Owen sends; the agent does not)

> Hi — I built a community MCP server for the DXRP API: one tool per operation,
> read-only by default, writes opt-in with a confirm gate, and the 39 portal-only
> routes excluded. It ships a typed client, an OpenAPI document generated from the
> portal bundle, and a searchable map of all 333 operations. It is not endorsed by
> DXRP and does not touch portal sessions or write-probe production. If it is
> useful, I would welcome a review or a pointer to anything the API team would
> rather I change. Repo: <link>. — Owen

Record DXRP's response in `HANDOFF.md`. Do not send a message on Owen's behalf.
