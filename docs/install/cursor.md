# Cursor

Cursor reads `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (project):

```json
{
  "mcpServers": {
    "dxrp": {
      "command": "uvx",
      "args": ["--from", "dist/dxrp_mcp-0.2.0-py3-none-any.whl", "dxrp-mcp"],
      "cwd": "/absolute/path/to/dxrp-mcp",
      "env": {
        "DXRP_API_KEY": "your-key",
        "DXRP_TENANT": "your-tenant-uuid"
      }
    }
  }
}
```

After the PyPI release, replace `args` with
`["--from", "dxrp-mcp==0.2.0", "dxrp-mcp"]` and drop `cwd`.

Keep the key out of a committed `.cursor/mcp.json`; use a global config or the
client's secret input. Read-only is the default; add `"--allow-writes"` only when
needed.
