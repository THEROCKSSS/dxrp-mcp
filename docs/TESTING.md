# Testing

The suite is offline by default. `uv run pytest` needs no credentials, no network and no running
service, and it is what CI runs on every pull request.

## The rule: a skip is a decision

A skipped test is never an accident here. Every skip **reason** must be recorded in
`tests/skip_allowlist.json` with **why it is allowed** and **when it is next reviewed**, and
`python tools/check_skips.py` fails the build when a reason appears without an entry.

An entry past its `review_after` date also fails. A decision that can quietly outlive its own
review date is not a decision, so the gate closes that loop rather than printing a date nobody
reads.

**What the gate does not cover, stated plainly:** it is scoped to *reasons*, not to individual
tests. The number of skipped tests is reported but never asserted, because `spec/probes.json`
legitimately changes size when the contract is re-extracted and a gate that breaks on that gets
switched off within a week. The consequence is that a **new** skip reusing an **already-approved
reason** passes the gate. Everything else — a new reason, a missing decision, a stale date, a
suite that could not run at all — fails.

An expected failure (`pytest.mark.xfail`) is reported in the JUnit report as a skipped test with
`type="pytest.xfail"`, so its reason is gated like any other skip. An xfail with no reason has an empty
message, which the gate treats as unmeasurable (exit 2) — give it a reason. An unexpected pass
(`XPASS`) is reported as a pass, not a skip.

## What is skipped, and why

Two reasons, sharing one underlying decision.

| Skipped | Where | Why |
| --- | --- | --- |
| Live shape checks, one per recorded `200` probe | `tests/test_contract.py` | Replays every recorded `200` probe against the live API to prove the contract has not drifted |
| 2 live MCP calls | `tests/test_mcp_server.py` | A real roster page and the `dxrp://openapi` resource, end to end |

The exact counts move whenever `spec/probes.json` is regenerated.
`python tools/check_skips.py --table` prints the current numbers beside their decisions, any
allowlist entry that matches no current skip, and whether an unused entry is past its review date —
so that output is the authority, not this table.

They are not in the default run because they hit production and share the key's
**10 requests / 10 seconds** budget. A CI job that ran them on every push would either rate-limit
itself or hammer the network for a repository that is mostly documentation changes.

They are also not merely deleted: they are the only thing that would catch the API changing shape
underneath the generated client, which is the highest-consequence failure this project has.

**Decision (2026-12-05):** they run **before a release**, not on every push. Review again
**2027-03-01**. If a credentialed CI job ever becomes worth the cost — a nightly job against a
staging tenant, say — that supersedes this and the allowlist entry moves with it.

## Running the live checks

From the repository root:

```bash
export DXRP_LIVE=1
export DXRP_API_KEY=…      # profile .env, never a file under git
export DXRP_TENANT=…       # the uuid prefix of roles[0] from GET /v1/identity/me
uv run pytest -m live
```

`-m live` selects exactly the tests that need the network. Without `DXRP_LIVE=1` they skip with a
recorded reason instead of failing.

The probe run is spaced `1.05 s` apart by design. Do not "speed it up" — the key's bucket is shared
across every call path, and a burst turns into `429` and a half-filled cache.

Never put a key in a workflow file, a PR body, or an issue. The one credentialed
workflow is the **manual TEST smoke**:

- `.forgejo/workflows/live-smoke.yaml` and `.github/workflows/live-smoke.yml` are
  `workflow_dispatch` only. They never run on a push or pull request.
- The credentials are the repo secrets `DXRP_TEST_API_KEY` and `DXRP_TEST_TENANT`,
  paired with the TEST network. The workflows never read a production secret.
- `uv run python tools/live_smoke.py` checks the key/tenant pair and calls five
  public read-only tools. It refuses unless `DXRP_SMOKE_NETWORK=test`.
- Run it **after the review verdict and before merge** when the change touches the
  server, catalog, transport, tools or dependencies, and paste the run URL into the
  PR checkbox.
- A DXRP key's `tenantPermissions` map is empty today, so the smoke covers the 27
  public tools and hides scoped ones. On TEST, `/v1/public/ruleset` answers `404`
  and `/v1/public/gamemode/default` answers `403`, so neither is in the smoke.
- GitHub's "Run workflow" button only appears once the file is on the default
  branch; Forgejo can dispatch from the PR branch.

The full `pytest -m live` suite replays recorded production probe IDs, so it is a
production check, not a TEST check. Do not point it at the TEST tenant and treat the
resulting `404`s as code failures.

## What CI proves

`.forgejo/workflows/ci.yaml` runs these steps, in this order:

1. checkout
2. install `uv` (pinned)
3. `uv sync --locked`
4. `ruff check .`
5. `pytest --junitxml="${RUNNER_TEMP:-/tmp}/dxrp-pytest.xml"` — the offline suite, writing its report
6. `tools/check_skips.py --junitxml "${RUNNER_TEMP:-/tmp}/dxrp-pytest.xml"` — reads that report; no second suite run
7. `tools/gen_client.py --check`
8. `tools/build_svgs.py --check`
9. `tools/build_diagrams.py --check`
10. `tools/build_map.py --check`
11. `tools/check_links.py`
12. `tools/check_docs.py` and `tools/build_official_coverage.py --check`
13. `tools/build_agent_docs.py --check`
14. `tools/sync_package_data.py --check`
15. `uv build` — wheel and sdist
16. install the wheel in a clean venv and smoke `--list-tools`

Step 16 asserts the tool count against `spec/tools.json` rather than a literal, so a catalog change
does not need a second edit to stay green.

`main` requires the `ci / test (pull_request)` status before a pull request can merge, and that
requirement applies to admins too.

`.github/workflows/ci.yml` runs the same `tools/check_skips.py` step, so a GitHub pull request is
gated the same way as a Forgejo one.

## The gate's exit codes

| Code | Meaning |
| --- | --- |
| 0 | every skip is a recorded, current decision |
| 1 | a skip reason has no entry, an entry is past its `review_after`, or the allowlist is missing/malformed |
| 2 | the run could not be judged — the suite did not run, the parser disagreed with pytest, or the run timed out |

Code 2 is separate on purpose. A suite that fails to collect produces no `SKIPPED` lines, and a tool
that read that as "no skips" would pass forever, so a run that cannot be measured is reported as
such rather than as a pass.

`--table` is a report, not a gate: it exits 0 unless the run cannot be measured (2) — including a
malformed allowlist — and it never fails on an undecided, overdue or unused entry.

Note the asymmetry, because it is deliberate: a **red suite that still produced skips** is only a
warning here — the suite's own CI step is the authority on failures, and duplicating that verdict
would let the two reports disagree. That warning path is for local runs: in CI the `pytest` step
fails the job before the gate step runs. A **red suite that produced nothing measurable** is exit 2,
because there is genuinely nothing to judge.

Four things the gate does defensively, each because it would otherwise disable the gate silently:

- When it runs the suite itself (local use, or no `--junitxml`), it removes `DXRP_LIVE`,
  `DXRP_API_KEY`, `DXRP_TENANT`, `PYTEST_ADDOPTS`, `PYTEST_PLUGINS` and `PYTHONPATH` from the
  environment. Exporting `DXRP_LIVE=1` is what the section above tells you to do; if that leaked in,
  the skipped tests would execute against production and the gate would see zero skips. The other
  three can turn the run into a collection-only pass, and a caller's `PYTHONPATH` can shadow the
  project's dependencies.
- It cross-checks what it parsed against the report's own `skipped` count. A parser that silently
  stops matching is a gate that silently stops working.
- A skipped test in the report with no reason, or a parsed count that disagrees with the report, is a
  **failure** (exit 2), not a clean run.
- The self-run has a 30-minute timeout; a hung suite reports `CANNOT DECIDE` instead of hanging CI.

In CI the gate reads the report the `pytest` step already wrote, so the suite runs once. `--junitxml`
trusts the report it is given, but a live run that executed every test produces zero skips; with
decisions in the allowlist that is exit 2, so the gate still fails closed. A rerun plugin that adds
`<testcase>` elements without bumping the suite's `tests` count also trips the cross-check; do not add
one without updating `_parse_junit`.

## Adding a test

- Offline tests go in `tests/` and must pass with no environment variables set.
- A test that needs the live API uses `@live_skip(LIVE_REASON)` (or `LIVE_CALL_REASON`) from
  `tests/_live.py`; it stacks `pytest.mark.live` and carries a reason that matches an allowlist
  entry.
- A test that needs neither credentials nor network is the default and needs no marker.
- Changing `tools/check_skips.py` or `tests/skip_allowlist.json` means running
  `tests/test_check_skips.py`, which covers the parsing, the strict-by-default matching and the
  overdue rule.
