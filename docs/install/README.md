# Install dxrp-mcp in an MCP client

The server speaks MCP over stdio by default, so any client that can launch a
process can use it. You need two values:

- `DXRP_API_KEY` — your DXRP API key
- `DXRP_TENANT` — the tenant uuid: the prefix of `roles[0]` from
  `GET /v1/identity/me`

Never put either value in a repository, screenshot or issue.

## Command

Once `1.0.1` is on PyPI, install from it; until then build the wheel and point `uvx` at it:

From the local wheel:

```bash
uv build
uvx --from dist/dxrp_mcp-1.0.1-py3-none-any.whl dxrp-mcp
```

From PyPI, once `1.0.1` is published:

```bash
uv tool install dxrp-mcp==1.0.1
```

Read-only is the default. Add `--allow-writes` only when you intend to use write
tools; each write still needs `confirm=true`.

## Pages

- [Generic stdio client](generic.md)
- [Claude Desktop](claude-desktop.md)
- [Codex CLI](codex.md)
- [Hermes](hermes.md)
- [VS Code](vscode.md)
- [Cursor](cursor.md)

For Streamable HTTP instead of stdio:

```bash
dxrp-mcp --transport http --host 127.0.0.1 --port 8765 --path /mcp
```

Loopback only by default. Do not expose it on a public interface without your own
authentication layer.
