# Hermes

Hermes runs MCP servers over stdio. Register the same command you would use in any
other stdio client:

```bash
uvx --from dxrp-mcp==0.2.0 dxrp-mcp
```

Until the PyPI release exists:

```bash
uv build
uvx --from dist/dxrp_mcp-0.2.0-py3-none-any.whl dxrp-mcp
```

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

A packaged Hermes plugin manifest is not part of 0.2.0; this is the stdio command
the plugin would wrap.
