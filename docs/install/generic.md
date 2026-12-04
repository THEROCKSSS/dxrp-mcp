# Generic stdio client

Most MCP clients take a JSON block with a command, arguments and environment.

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

Once `1.0.1` is on PyPI, install from it; until then use the local wheel:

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

Verify the launch before adding it to a client:

```bash
export DXRP_API_KEY=...   # prefer a secret manager or env file over typed history
export DXRP_TENANT=...
uvx --from dist/dxrp_mcp-1.0.1-py3-none-any.whl dxrp-mcp --list-tools
```

The output is JSON with `count` (read-only tools for a typical key: 115) and
`tools`. No network call is made for `--list-tools`.

For write tools add `--allow-writes` to `args`. Every write then needs
`confirm=true`; `dry_run=true` previews the request.
