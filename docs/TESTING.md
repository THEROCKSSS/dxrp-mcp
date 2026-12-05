# Testing

The suite is offline by default. `uv run pytest` needs no credentials, no network, and no
running service, and it is what CI runs on every pull request.

## The rule: a skip is a decision

A skipped test is never an accident here. Every skip reason must be recorded in
`tests/skip_allowlist.json` with **why it is allowed** and **when it is next reviewed**, and
`python tools/check_skips.py` fails the build when a skip appears without an entry.

That gate exists because a suite whose skips accumulate quietly stops meaning anything. The
count is reported, never asserted: `spec/probes.json` legitimately changes size when the API
contract is re-extracted, and a gate that breaks on that would be switched off within a week.
The decision is what has to hold.

## What is skipped, and why

Two reasons, both the same underlying decision.

| Skipped | Where | Why |
| --- | --- | --- |
| 74 live shape checks | `tests/test_contract.py` | Replays every recorded `200` probe against the live API to prove the contract has not drifted |
| 2 live MCP calls | `tests/test_mcp_server.py` | A real roster page and the `dxrp://openapi` resource, end to end |

They are not in the default run because they hit production and share the key's
**10 requests / 10 seconds** budget. A CI job that ran them on every push would either rate-limit
itself or hammer the network for a repository that is mostly documentation changes.

They are also not merely deleted: they are the only thing that would catch the API changing shape
underneath the generated client, which is the highest-consequence failure this project has.

**Decision (2026-12-05):** they run **before a release**, not on every push. Review again
**2027-03-01**. If a credentialed CI job ever becomes worth the cost — for example a nightly job
against a staging tenant — that supersedes this and the allowlist entry moves with it.

## Running the live checks

```bash
cd "…/projects/dxrp-mcp"
export DXRP_LIVE=1
export DXRP_API_KEY=…      # profile .env, never a file under git
export DXRP_TENANT=…       # the uuid prefix of roles[0] from GET /v1/identity/me
uv run pytest
```

The probe run is spaced `1.05 s` apart by design. Do not "speed it up" — the key's bucket is
shared across every call path, and a burst turns into `429` and a half-filled cache.

Never put a key in a workflow file, a PR body, or an issue. If this ever moves into CI, the
credentials go in the Forgejo Actions secret store and nowhere else.

## What CI proves

`.forgejo/workflows/ci.yaml` runs, in order:

1. locked dependency sync
2. `ruff check .`
3. `pytest` — the offline suite
4. every generated-file `--check` (client, SVGs, diagrams, tool map, agent docs, package data)
5. `tools/check_docs.py` — no documented route the API does not have
6. `tools/check_skips.py` — no undecided skip
7. wheel and sdist build
8. install the wheel in a clean venv and smoke `--list-tools`

Step 8 asserts the tool count against `spec/tools.json` rather than a literal, so a catalog change
does not need a second edit to stay green.

`main` requires the `ci / test (pull_request)` status before a pull request can merge. That
requirement applies to admins too.

## Adding a test

- Offline tests go in `tests/` and must pass with no environment variables set.
- A test that needs the live API gets `@live` and a reason that matches an allowlist entry.
- A test that needs neither credentials nor network is the default and needs no marker.
