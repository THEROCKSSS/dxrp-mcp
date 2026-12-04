# Claude Desktop

Edit the Claude Desktop config file:

- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "dxrp": {
      "command": "uvx",
      "args": ["--from", "dxrp-mcp==1.0.1", "dxrp-mcp"],
      "env": {
        "DXRP_API_KEY": "your-key",
        "DXRP_TENANT": "your-tenant-uuid"
      }
    }
  }
}
```

Once `1.0.1` is on PyPI, the first config works. Until then, use the wheel path
and an absolute `cwd`:

```json
{
  "mcpServers": {
    "dxrp": {
      "command": "uvx",
      "args": ["--from", "dist/dxrp_mcp-1.0.1-py3-none-any.whl", "dxrp-mcp"],
      "cwd": "C:/path/to/dxrp-mcp",
      "env": {
        "DXRP_API_KEY": "your-key",
        "DXRP_TENANT": "your-tenant-uuid"
      }
    }
  }
}
```

Restart Claude Desktop. The read-only tools appear as `dxrp_*`. Add
`--allow-writes` to `args` only when you need writes; they remain confirm-gated.

Troubleshooting:

- `dxrp-mcp: no credentials` — the `env` block is missing or the client did not
  restart.
- 27 tools instead of 115 — the key's scopes are narrow; that is the scope gate.
- 403 on a call — the tenant does not match the key; run `dxrp-mcp --doctor`.
