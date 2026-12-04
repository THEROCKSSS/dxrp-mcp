# Hermes plugin package

This directory is a portable **Agent Plugins v1** package for the lab Forgejo. External users can install the CLI from PyPI; the plugin path below needs the Forgejo host. Hermes installs it as a
plugin, reads `mcp.json`, and launches the `dxrp-mcp` stdio server.

| File | Purpose |
|---|---|
| `plugin.json` | Plugin identity, version and Hermes trust metadata |
| `mcp.json` | One stdio MCP server named `dxrp`, forwarding `DXRP_API_KEY` and `DXRP_TENANT` |

## Install

Prerequisite: the CLI is installed from PyPI, so the plugin's `dxrp-mcp` command
resolves on PATH.

```bash
uv tool install dxrp-mcp==1.0.1
# uv tool installs into ~/.local/bin; make sure Hermes sees it
export PATH="$HOME/.local/bin:$PATH"
export FORGEJO_HOST=your-forgejo-host

hermes plugins install \
  "ssh://git@${FORGEJO_HOST}/agentsoul/dxrp-mcp.git/integrations/hermes"
hermes plugins enable dxrp-mcp
```

The installer clones the repository, selects `integrations/hermes`, validates the
portable manifest and copies only this directory into the profile's `plugins/`
folder. Installing does not download or execute anything at launch.

## Validate

```bash
hermes plugins validate "integrations/hermes"
hermes plugins doctor dxrp-mcp
hermes plugins show dxrp-mcp
```

Expected validation:

```text
✓ portable manifest — plugin.json parses (Agent Plugins v1)
✓ manifest fields — name present
✓ server trust: dxrp — untrusted (Hermes asks before every write-capable tool call)
✓ security scan — safe
◆ Isolation — portable plugin (no Python): runs anywhere
Validation passed.
```

## Trust

`trust` is `untrusted`, so Hermes asks before any write-capable tool call. The
server itself is read-only by default: write tools are hidden unless started with
`--allow-writes`, and every write still needs `confirm=true`.

The plugin never fetches a PyPI package at launch. It runs the installed
`dxrp-mcp` console script, so a squatted package name cannot be swapped in
between install and use.

## Live trace

A one-shot Hermes agent loaded the plugin and called
`mcp__dxrp__dxrp_public_get_servers`; the server answered with six live servers
and the first reported six players. The full trace is rendered at
[`../../docs/plugin/index.html`](../../docs/plugin/index.html).
