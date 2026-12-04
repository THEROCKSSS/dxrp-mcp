# VS Code

VS Code's MCP support reads a workspace `.vscode/mcp.json` (or a user-level
equivalent). Use the same stdio command as any other client:

```json
{
  "servers": {
    "dxrp": {
      "type": "stdio",
      "command": "uvx",
      "args": ["--from", "dist/dxrp_mcp-1.0.1-py3-none-any.whl", "dxrp-mcp"],
      "cwd": "${workspaceFolder}",
      "env": {
        "DXRP_API_KEY": "${input:dxrp-key}",
        "DXRP_TENANT": "${input:dxrp-tenant}"
      }
    }
  },
  "inputs": [
    {
      "id": "dxrp-key",
      "type": "promptString",
      "description": "DXRP API key",
      "password": true
    },
    {
      "id": "dxrp-tenant",
      "type": "promptString",
      "description": "DXRP tenant UUID"
    }
  ]
}
```

Once `1.0.1` is on PyPI, replace `args` with
`["--from", "dxrp-mcp==1.0.1", "dxrp-mcp"]` and drop `cwd`.

Read-only is the default. Add `"--allow-writes"` to `args` only for a session
that needs writes; every write still needs `confirm=true`.
