---
name: Bug report
about: Something in the client, server or generated catalog is wrong
labels: bug
---

## What happened

## What you expected

## Command / tool call

```text
(paste the command or the MCP tool name and arguments; redact the key and tenant)
```

## Output

```text
(paste the error; include the traceId if the API returned one)
```

## Environment

- `dxrp-mcp --version` or package version:
- Python:
- OS:
- Transport (stdio / http):
- Read-only or `--allow-writes`:

## Checks

- [ ] I did not include `DXRP_API_KEY`, `DXRP_TENANT`, player records or trace payloads.
- [ ] I ran `dxrp-mcp --doctor` and pasted the non-secret lines if relevant.
