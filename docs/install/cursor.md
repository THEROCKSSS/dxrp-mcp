# Cursor

Cursor reads `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (project):

```json
{
  "mcpServers": {
    "dxrp": {
      "command": "uvx",
      "args": ["--from", "dist/dxrp_mcp-1.0.1-py3-none-any.whl", "dxrp-mcp"],
      "cwd": "/absolute/path/to/dxrp-mcp",
      "env": {
        "DXRP_API_KEY": "your-key",
        "DXRP_TENANT": "your-tenant-uuid"
      }
    }
  }
}
```

Once `1.0.1` is on PyPI, replace `args` with
`["--from", "dxrp-mcp==1.0.1", "dxrp-mcp"]` and drop `cwd`.

Keep the key out of a committed `.cursor/mcp.json`; use a global config or the
client's secret input. Read-only is the default; add `"--allow-writes"` only when
needed.
