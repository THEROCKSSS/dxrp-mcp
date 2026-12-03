# Codex CLI

Add an MCP server to `~/.codex/config.toml`:

```toml
[mcp_servers.dxrp]
command = "uvx"
args = ["--from", "dxrp-mcp==0.2.0", "dxrp-mcp"]
env = { DXRP_API_KEY = "your-key", DXRP_TENANT = "your-tenant-uuid" }
```

Until the PyPI release exists, point at the wheel:

```toml
[mcp_servers.dxrp]
command = "uvx"
args = ["--from", "dist/dxrp_mcp-0.2.0-py3-none-any.whl", "dxrp-mcp"]
cwd = "C:/path/to/dxrp-mcp"
env = { DXRP_API_KEY = "your-key", DXRP_TENANT = "your-tenant-uuid" }
```

Read-only is the default. Add `"--allow-writes"` to `args` only for a session that
needs writes; every write still needs `confirm=true`.

Equivalent stdio command outside Codex:

```bash
export DXRP_API_KEY=...   # prefer a secret manager or env file over typed history
export DXRP_TENANT=...
uvx --from dist/dxrp_mcp-0.2.0-py3-none-any.whl dxrp-mcp
```
