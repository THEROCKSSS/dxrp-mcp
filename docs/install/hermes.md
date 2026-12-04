# Hermes

Hermes runs MCP servers over stdio. Install from PyPI, or build the wheel and run it directly:

```bash
uv build
uvx --from dist/dxrp_mcp-1.0.1-py3-none-any.whl dxrp-mcp
```

Install the CLI explicitly and launch it:

```bash
uv tool install dxrp-mcp==1.0.1
dxrp-mcp
```

For the portable plugin package, trust metadata and a verified subagent trace, see
[`../plugin/index.html`](../plugin/index.html) and
[`../../integrations/hermes/README.md`](../../integrations/hermes/README.md).

Provide `DXRP_API_KEY` and `DXRP_TENANT` in the server's environment. Keep it
read-only unless the task needs writes; then add `--allow-writes` and confirm each
write explicitly.

A first check inside the client:

1. `tools/list` returns `dxrp_*` tools (27 for a public-scope key, 115 for a
   typical read-only key).
2. `dxrp_servers_get_all` returns the server list.
3. `dxrp://catalog` reads the generated tool catalog.

Streamable HTTP is available if your Hermes build prefers it:

```bash
dxrp-mcp --transport http --host 127.0.0.1 --port 8765 --path /mcp
```

The portable package wraps this command; see below.

## Portable plugin package

The repo ships an Agent Plugins v1 package at `integrations/hermes/`
(`plugin.json` + `mcp.json`). It declares `trust: untrusted`, so Hermes asks
before any write-capable tool call; read tools pass through.

```bash
hermes plugins validate integrations/hermes
hermes plugins doctor integrations/hermes
hermes plugins install agentsoul/dxrp-mcp/integrations/hermes
hermes plugins enable dxrp-mcp
```

Portable packages install disabled and the MCP child gets a filtered
environment, so `DXRP_API_KEY` and `DXRP_TENANT` must be set in the profile or
shell for the `${...}` forwarding to work.

The package launches the installed `dxrp-mcp` console script. It never downloads or
executes a package at launch, so the PyPI name cannot be squatted between install
and use. Install the CLI first:

```bash
# from the local wheel
uv tool install dist/dxrp_mcp-1.0.1-py3-none-any.whl
# once 1.0.1 is on PyPI, use instead:
# uv tool install dxrp-mcp==1.0.1
```

If `uv tool`'s bin directory is not on the Hermes PATH, override the server entry
in `config.yaml` with the wheel command:

```yaml
mcp_servers:
  dxrp:
    command: uvx
    args: ["--from", "dist/dxrp_mcp-1.0.1-py3-none-any.whl", "dxrp-mcp"]
    cwd: C:/path/to/dxrp-mcp
```

`hermes plugins doctor` reports `registrations: 0 tool(s)` because it does not
connect MCP servers; that is expected.

