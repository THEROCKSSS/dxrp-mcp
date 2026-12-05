# Security policy

## Reporting

Do not open a public issue containing a key, a tenant uuid, a player record or a
trace payload. Contact the maintainer privately first (Owen, via the Forgejo
account that owns the repository, or the GitHub account `THEROCKSSS`). If the
report is about the DXRP API itself, report it to the DXRP operators, not here.

## Supported versions

| Version | Supported |
|---|---|
| 1.0.x | yes |
| older | no |

## Threat model

This is a local MCP server that holds an API key and can perform writes when
explicitly enabled. The relevant threats are:

1. **Key disclosure.** The key is read from the environment, never written to the
   repo, logs, errors or tool output. The HTTP layer refuses non-HTTPS base URLs
   and redirects so the key cannot be forwarded to another host.
2. **Accidental writes.** Read-only is the default. A write tool is absent unless
   `--allow-writes` is set, and every write requires `confirm=true`. `dry_run=true`
   must never send a request.
3. **Tenant confusion.** A key bound to another tenant can still answer 200 on
   `identity/me`. `doctor` performs a tenant-scoped read and warns on a 403.
4. **Over-broad tool surface.** Tools whose scope the key lacks are not listed.
   Session-only operations (portal cookie) are hidden from API-key servers unless
   explicitly requested.
5. **Supply chain.** CI pins `uv` and the checkout action, and does not pipe a
   remote install script into a shell.
6. **Data exposure.** The server returns what the API returns; it does not cache
   player records to disk or include them in logs. Resources are generated from
   the catalog or read live.

## Non-goals

- Multi-tenant administration, key management and backup/restore.
- Portal-session automation; `session_only` operations are out of scope for an
  API-key deployment.
- Protecting a machine that is already compromised. Run the server on a host you
  trust, with the key in the environment rather than a shell history.

## Operational guidance

- Use a key scoped to the minimum needed. Prefer read-only mode.
- Keep `DXRP_API_KEY` and `DXRP_TENANT` out of shell history, screenshots and
  issue bodies.
- Treat `--allow-writes` as a deliberate, temporary mode; do not bake it into a
  shared config.
- Review the generated diff before releasing: `tools/*.py --check` is the gate.
