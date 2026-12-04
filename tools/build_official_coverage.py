#!/usr/bin/env python3
"""Generate the official-docs coverage report and upstream proposal.

    docs/api/official-docs-coverage.md
    docs/api/official-docs-update.md

The source snapshot lives in ``spec/official_docs.json``. Regenerate when the
official page changes; ``--check`` is wired into CI so this cannot drift
silently.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "spec" / "tools.json"
OFFICIAL = ROOT / "spec" / "official_docs.json"
ERRORS = ROOT / "docs" / "api" / "errors.md"
COVERAGE = ROOT / "docs" / "api" / "official-docs-coverage.md"
UPDATE = ROOT / "docs" / "api" / "official-docs-update.md"


def load() -> tuple[dict, dict]:
    catalog = json.loads(TOOLS.read_text(encoding="utf-8"))
    official = json.loads(OFFICIAL.read_text(encoding="utf-8"))
    if official.get("schema_version") != 1:
        raise ValueError("unsupported official_docs.json schema_version")
    return catalog, official


def live_path_from(example: dict) -> str:
    """Strip the recorded wrong base prefix from the documented path."""
    prefix = example["wrong_base_prefix"]
    if not example["path"].startswith(prefix + "/"):
        raise ValueError("documented path does not start with wrong_base_prefix")
    return example["path"][len(prefix) :]


def surfaces(tools: list[dict]) -> tuple[list[dict], list[dict]]:
    """Empty-scope (likely public) and unverified (no scope) operations."""
    public = [tool for tool in tools if tool["scope"] == ""]
    unverified = [tool for tool in tools if tool["scope"] is None]
    return public, unverified


def repo_error_codes() -> tuple[list[str], set[str]]:
    """Status codes and the matched section headings in errors.md."""
    codes: set[str] = set()
    found: set[str] = set()
    in_status_section = False
    for line in ERRORS.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_status_section = line.strip() in (
                "## Status codes",
                "## Error shapes by endpoint class",
            )
            if in_status_section:
                found.add(line.strip())
        elif in_status_section and line.startswith("|"):
            codes.update(re.findall(r"`(\d{3})`", line))
    return sorted(codes), found


def build_coverage(catalog: dict, official: dict) -> str:
    tools = [tool for group in catalog["groups"] for tool in group["tools"]]
    counts = Counter(tool["scope"] if tool["scope"] is not None else "<no-scope>" for tool in tools)
    session_counts = Counter(tool["scope"] for tool in tools if tool["session_only"])
    scopes = official["scopes"]
    example = official["documented_examples"][0]
    live_path = example["live_path"]
    if live_path_from(example) != live_path:
        raise ValueError("documented example path and live_path disagree")
    scope_names = list(scopes)
    named = sum(counts.get(scope, 0) for scope in scope_names)
    totals = catalog["totals"]
    public, unverified = surfaces(tools)
    if named + len(public) + len(unverified) != totals["tools"]:
        raise ValueError("scope split does not add up to catalog totals")
    if any(tool["access"] != "write" for tool in unverified):
        raise ValueError("unverified scope bucket contains a non-write operation")
    repo_codes, repo_sections = repo_error_codes()
    if not repo_codes:
        raise ValueError("no status codes found in docs/api/errors.md")
    required_sections = {"## Status codes", "## Error shapes by endpoint class"}
    if not required_sections <= repo_sections:
        raise ValueError(f"missing status tables: {sorted(required_sections - repo_sections)}")
    reads = sum(1 for tool in tools if tool["access"] == "read")
    if reads != totals["read"]:
        raise ValueError("totals.read disagrees with the tool list")
    session_only = [tool for tool in tools if tool["session_only"]]
    if any(tool["access"] != "read" for tool in session_only):
        raise ValueError("session-only operation is a write; totals need updating")
    # read_only is derived, not read minus 39.
    read_only = reads - len(session_only)
    tags = len({tool["tag"] for tool in tools})
    paths = len({tool["path"] for tool in tools})
    tag_pages = [p for p in (ROOT / "docs/api/endpoints").glob("*.md") if p.name != "README.md"]
    if len(tag_pages) != tags:
        raise ValueError(f"{tags} tags but {len(tag_pages)} endpoint pages")
    unused = [scope for scope in scope_names if counts.get(scope, 0) == 0]
    public_examples = ", ".join(f"`{tool['verb']} {tool['path']}`" for tool in public[:5])
    if len(public) > 5:
        public_examples += " …"
    unverified_examples = ", ".join(f"`{tool['name']}`" for tool in unverified[:5])
    if len(unverified) > 5:
        unverified_examples += " …"

    lines: list[str] = []
    add = lines.append
    add("# Official API docs vs this reference")
    add("")
    add(
        f"> **Source:** <{official['source_url']}> (captured {official['captured']}"
        f" {official['captured_timezone']})"
    )
    add(f"> **Official markdown:** <{official['source_markdown']}>")
    add("> **Generated by:** `tools/build_official_coverage.py`; `--check` runs in CI. Do not edit by hand.")
    add("> **Companion:** [official-docs-update.md](official-docs-update.md) is an unsubmitted proposal.")
    add("")
    add("## The short version")
    add("")
    add(
        "The official page is a **getting-started guide**, not an endpoint reference. It covers key"
        " creation, the two headers, the rate limit, the scope list and the basic status codes. It then"
        f' says outright: **"{official["explicit_gap"]}"** Its only endpoint example,'
        f" `{official['documented_examples'][0]['method']} {official['documented_examples'][0]['path']}`,"
        f" uses the wrong base path — the live route is"
        f" `{example['method']} {live_path}`."
    )
    add("")
    add(
        f"This repository documents **{totals['tools']} operations on {paths} paths** ({tags} tags):"
        f" **{totals['read']} read**, **{totals['write']} write**, **{totals['verified']} verified live"
        f" against the API**, and **{totals['session_only']} portal-session-only**. It maps **{len(scope_names) - len(unused)}"
        f" of the {len(scope_names)}** published scopes to at least one operation."
    )
    if unused:
        add("")
        if len(unused) == 1:
            add(
                f"The exception is `{unused[0]}`, which appears on the official page but matches no"
                " operation in the extracted portal bundle (see [Scope parity](#scope-parity))."
            )
        else:
            add(
                "The exceptions are "
                + ", ".join(f"`{scope}`" for scope in unused)
                + ", which appear on the official page but match no operation in the extracted"
                " portal bundle (see [Scope parity](#scope-parity))."
            )

    add("")
    add("## What the official page covers")
    add("")
    add("| Section | What it says | Verdict | Where this repo fills it |")
    add("|---|---|---|---|")
    for section in official["sections"]:
        covers = section["covers"]
        if section.get("covers_from") == "error_codes":
            codes = ", ".join(str(code) for code in official["error_codes"])
            covers = f"{len(official['error_codes'])} status codes ({codes})."
        add(
            f"| **{section['name']}** | {covers} | {section['status']} |"
            f" {section['fill']} |"
        )

    add("")
    add("## What is missing")
    add("")
    add("| Gap | Official page | This reference |")
    add("|---|---|---|")
    rows = [
        (
            "Endpoint inventory",
            (
                f"One example (`{official['documented_examples'][0]['method']} "
                f"{official['documented_examples'][0]['path']}`), no list."
            ),
            f"[`spec/openapi.yaml`](../../spec/openapi.yaml) covers all {totals['tools']} operations.",
        ),
        (
            "Method and path per operation",
            "Not published.",
            (
                f"`{paths}` paths across `{tags}` tags, also in [endpoints/](endpoints/README.md) and the"
                " searchable [tool map](../map/index.html)."
            ),
        ),
        (
            "Request bodies, path/query parameters",
            "Not published.",
            "OpenAPI 3.1 schemas generated from the portal bundle.",
        ),
        (
            "Response models and per-operation status codes",
            "Not published.",
            "Response schemas and observed statuses in the OpenAPI document.",
        ),
        (
            "Empty-scope surface",
            "Says every request must be authenticated.",
            (
                f"{len(public)} operations have an empty scope: {public_examples}. Empty scope is not"
                " proof of keyless access; verify with a keyless read before publishing."
            ),
        ),
        (
            "Portal-session-only operations",
            "Not mentioned; an API key cannot reach them.",
            (
                f"{totals['session_only']} operations marked `session_only`, hidden behind"
                " `--include-session-only`."
            ),
        ),
        (
            "Scope-to-operation mapping",
            "Scope descriptions only, no endpoints attached.",
            "[scopes.md](scopes.md) plus the count table below.",
        ),
        (
            "Write safety",
            "Not mentioned.",
            "Writes are hidden unless `--allow-writes`; each needs `confirm=true` or `dry_run=true`.",
        ),
        (
            "Unverified write scopes",
            "No way to tell which scopes are authoritative.",
            (
                f"{len(unverified)} write operations have no scope in the bundle: {unverified_examples};"
                " `--allow-unverified-scopes` is required."
            ),
        ),
        (
            "Error envelope",
            "Bare status codes only.",
            "[errors.md](errors.md): RFC 7807 `problem+json`, `traceId`, 204/409, Cloudflare 1010.",
        ),
        (
            "Language examples",
            f"{len(official['languages'])} snippets for one endpoint.",
            "Every endpoint page carries a correct `/v1` example.",
        ),
        (
            "Provenance and verification",
            "None.",
            "[provenance.md](provenance.md): bundle URL, extraction date, probe state per operation.",
        ),
    ]
    for gap, official_col, repo_col in rows:
        add(f"| **{gap}** | {official_col} | {repo_col} |")

    add("")
    add("## Numbers at a glance")
    add("")
    add("| Measure | Official page | This reference |")
    add("|---|---|---|")
    add(
        f"| Endpoint examples | {len(official['documented_examples'])} | {totals['tools']} operations |"
    )
    add(
        f"| Paths | {len(official['documented_examples'])} documented"
        f" ({'wrong base path' if example.get('path_is_wrong') else 'correct base path'}) | {paths} |"
    )
    add(f"| Tags / groups | 0 | {tags} tags, {len(catalog['groups'])} MCP groups |")
    add(f"| Request/response schemas | 0 | OpenAPI 3.1 for {totals['tools']} operations |")
    add(
        f"| Scopes | {len(scope_names)} + `{official['wildcard']}` |"
        f" {len(scope_names) - len(unused)} used; {len(unused)} published but unused |"
    )
    add(
        f"| Status codes | {len(official['error_codes'])} |"
        f" {len(repo_codes)} (main and mutation tables) |"
    )
    add(
        f"| Language examples | {len(official['languages'])} | every endpoint page, in one language each |"
    )
    add(f"| Empty-scope operations | not mentioned | {len(public)} |")
    add(f"| Session-only operations | not mentioned | {totals['session_only']} |")
    add(f"| Live-verified operations | not mentioned | {totals['verified']} |")
    add(f"| Generated endpoint pages | 0 | {len(tag_pages)} tag pages |")

    add("")
    add("## Scope parity")
    add("")
    add(
        "Every scope used by this catalog appears in the official scope table — no invented scopes."
        f" {len(scope_names) - len(unused)} of {len(scope_names)} published scopes gate at least one"
        " catalog operation;"
        f" {sum(1 for scope in scope_names if counts.get(scope, 0) - session_counts.get(scope, 0) > 0)}"
        " also gate a key-callable operation. Unused scopes are marked **unused**."
    )
    add("")
    add("| Scope | Official description | Tools | Key-callable | Status |")
    add("|---|---|---:|---:|---|")
    for scope in scope_names:
        count = counts.get(scope, 0)
        key_callable = count - session_counts.get(scope, 0)
        if count == 0:
            status = "**unused**"
        elif key_callable == 0:
            status = "session-only"
        elif session_counts.get(scope, 0):
            status = f"{session_counts[scope]} session-only"
        else:
            status = "—"
        add(f"| `{scope}` | {scopes[scope]} | {count} | {key_callable} | {status} |")
    add("")
    add("Key-callable = not session-only. Empty-scope operations are counted separately above.")
    add("")
    add(
        f"{named} operations carry one of these named scopes; {len(public)} use the public empty"
        f" scope; {len(unverified)} have no scope in the bundle."
        f" Total: **{named + len(public) + len(unverified)}**."
    )

    add("")
    add("## Corrections the official page needs")
    add("")
    add(
        f"1. **Base path.** All {len(official['languages'])} examples use"
        f" `https://api.dxrp.net{example['path']}`. The live route is"
        f" `https://api.dxrp.net{live_path}`;"
        f" `{example['path']}` answers `404 {{\"detail\":\"No such endpoint.\"}}` in live checks."
        f" Replace `{example['wrong_base_prefix']}/v1/` with `/v1/` everywhere."
    )
    add(
        "2. **\"All requests must be authenticated\" may be too broad.** The catalog has"
        f" {len(public)} operations with an empty scope. Verify whether those accept keyless"
        " requests, then split the docs into keyed, keyless and portal-session surfaces."
    )
    add(
        "3. **Tenant discovery.** The devtools recipe works, but it is brittle. In live checks,"
        " `GET /v1/identity/me` returns `roles` such as `[\"<tenant>:rank:apikey\"]`; the prefix is"
        " the tenant. Document that instead, or alongside the devtools method."
    )
    add(
        "4. **Error envelope.** The table lists status codes only. Real errors are RFC 7807"
        " `application/problem+json` with a `traceId`; add a sample, 204 and 409, and note that an"
        " unauthenticated request can 404 before it reaches the route."
    )
    add(
        "5. **Scope table.** It is a name list, not a permission map. Link each scope to the"
        " operations it gates. Clarify `portal.access`"
        f" ({counts.get('portal.access', 0)} operations,"
        f" {session_counts.get('portal.access', 0)} session-only) and"
        f" `players.view_incognito` ({counts.get('players.view_incognito', 0)} operations in the"
        " bundle)."
    )
    add(
        "6. **Split the surfaces.** State that some portal operations are session-only and cannot be"
        f" called with an API key ({totals['session_only']} here), and that public endpoints need no"
        " key."
    )
    add(
        f"7. **Mark unverified scopes.** {len(unverified)} write operations have no scope in the"
        " portal bundle. Do not imply every operation has a documented permission until that is true."
    )
    add(
        "8. **Publish the schema.** The page says the endpoint schema is not documented. Generating"
        " an OpenAPI 3.1 file from the portal bundle and publishing it here would close the largest gap."
    )

    add("")
    add("## Using the two references together")
    add("")
    add(
        "- Use the **official page** for creating a key, understanding the two headers, the rate"
        " limit and the scope names."
    )
    add(
        "- Use **this reference** for the method, path, parameters, body and response of a specific"
        " operation: [endpoints/](endpoints/README.md), [OpenAPI](../../spec/openapi.yaml), or the"
        " [tool map](../map/index.html)."
    )
    add(
        "- Use the **MCP server** when the consumer is an agent: the read-only listing exposes"
        f" {read_only} tools, writes add the rest behind `--allow-writes`."
    )

    add("")
    add("## Regenerating")
    add("")
    add("```bash")
    add("python tools/build_official_coverage.py          # rewrite both docs")
    add("python tools/build_official_coverage.py --check  # fail on drift")
    add("```")
    add("")
    add(
        "Status codes are read from the tables in `docs/api/errors.md`; editing those tables"
        " requires regenerating this report. Update `spec/official_docs.json` when the official page"
        " changes, then regenerate."
    )
    add("")
    return "\n".join(lines)


def build_update(catalog: dict, official: dict) -> str:
    tools = [tool for group in catalog["groups"] for tool in group["tools"]]
    counts = Counter(tool["scope"] if tool["scope"] is not None else "<no-scope>" for tool in tools)
    session_counts = Counter(tool["scope"] for tool in tools if tool["session_only"])
    totals = catalog["totals"]
    public_tools, unverified_tools = surfaces(tools)
    public = len(public_tools)
    unverified = len(unverified_tools)
    example = official["documented_examples"][0]
    live_path = example["live_path"]
    if live_path_from(example) != live_path:
        raise ValueError("documented example path and live_path disagree")
    lines = [
        "# Proposed update to the official API documentation",
        "",
        "**Status:** proposal only. Not submitted to `dxura/dxrp`. Owen or the DXRP maintainers must",
        "approve any upstream change before it is published.",
        "",
        (
            f"**Target:** `docs/api/api-documentation.md` in `dxura/dxrp`, the source for"
            f" <{official['source_url']}>."
        ),
        "",
        "**Why:** the page is the public front door for the API, but it explicitly says the endpoint",
        (
            " schema is not documented "
            f'("{official["explicit_gap"]}"), and its only example uses a path that returns 404.'
        ),
        "",
        "## Blocking fixes",
        "",
        f"### 1. Replace `{example['wrong_base_prefix']}/v1` with `/v1`",
        "",
        (
            f"The page uses `{example['path']}` in the authentication block and in every language"
            f" example. The live API serves `/v1`; the `{example['wrong_base_prefix']}/v1` path answers"
            ' `404 {"detail":"No such endpoint."}` in our live checks.'
        ),
        "",
        "```diff",
        f"- {example['method']} {example['path']} HTTP/1.1",
        f"+ {example['method']} {live_path} HTTP/1.1",
        "```",
        "",
        f"The same replacement applies to all {len(official['languages'])} snippets:",
        "",
        "```diff",
        f"- https://api.dxrp.net{example['path']}",
        f"+ https://api.dxrp.net{live_path}",
        "```",
        "",
        "### 2. Correct the authentication claim",
        "",
        (
            "The opening sentence says every request must be authenticated. That may be too broad:"
            f" the catalog records {public} operations with an empty scope. Verify whether those"
            " accept keyless requests, then replace it with a three-way split."
        ),
        "",
        "```markdown",
        "Most requests need two headers: `X-Api-Key` and `X-Tenant`. Operations with an empty",
        "scope in the portal bundle may accept keyless requests; verify before publishing. Portal-",
        "session operations cannot be called with an API key at all; use the portal.",
        "```",
        "",
        "### 3. Replace the devtools tenant recipe with an API call",
        "",
        "The browser Network tab works, but it is brittle and leaks the tenant into screenshots.",
        "In our live checks, `GET /v1/identity/me` is the authoritative source:",
        "",
        "```bash",
        'curl https://api.dxrp.net/v1/identity/me \\',
        '  -H "X-Api-Key: $DXRP_API_KEY" \\',
        '  -H "X-Tenant: $DXRP_TENANT"',
        "```",
        "",
        "```json",
        '{"roles":["<tenant>:rank:apikey"],"tenantPermissions":{},"tenantFeatures":{}}',
        "```",
        "",
        "The prefix before `:rank:` is the tenant id. Keep the devtools method as a fallback, not",
        "the primary instruction.",
        "",
        "## Publish the endpoint schema",
        "",
        "The page currently tells readers to open devtools and click around. Replace that section",
        "with a generated reference:",
        "",
        "```markdown",
        "## Endpoints",
        "",
        f"The full schema for all {totals['tools']} operations is published as OpenAPI 3.1 at",
        "`/docs/api/openapi.yaml`. Browse by tag:",
        "",
        "- Players and identity",
        "- Servers, world and moderation",
        "- Items, economy and store",
        "- Addons, maps, gamemodes and rulesets",
        "",
        "Each operation lists its method, path, scopes, parameters, request body and response.",
        "```",
        "",
        "Generate it from the same portal bundle the docs already rely on, and keep it next to",
        "`api-documentation.md` so the two cannot drift.",
        "",
        "## Error reference additions",
        "",
        "Keep the status-code table but add the envelope and the cases that currently produce",
        "confusing 404s:",
        "",
        "```json",
        "{",
        '  "type": "https://tools.ietf.org/html/rfc9110#section-15.5.5",',
        '  "title": "Not found",',
        '  "status": 404,',
        '  "detail": "No such endpoint.",',
        '  "instance": "/v1/players",',
        '  "traceId": "0HNQGB2EUFLU0:00000069"',
        "}",
        "```",
        "",
        "- Add `204` (empty success) and `409` (conflict on a mutation).",
        "- Say that an unauthenticated request can answer `404` before it reaches the route.",
        "- Note that Cloudflare can answer `403 error_code: 1010` before the API sees the request.",
        "",
        "## Scope table clarifications",
        "",
        "- Add an \"Operations\" column, or link each scope to a generated tag page.",
        (
            "- Clarify `portal.access`: the catalog attaches it to"
            f" {counts.get('portal.access', 0)} operations, of which"
            f" {session_counts.get('portal.access', 0)} are session-only; state which identity/config/"
            "media/dashboard operations are key-callable."
        ),
        "- Clarify `players.view_incognito`: it appears in the scope table but no operation in the",
        "  portal bundle uses it. Either attach it to the player-list operation or remove it from",
        "  the public list.",
        f"- State that {unverified} write operations have no scope in the bundle, so their permission",
        "  is not documented rather than implied.",
        "",
        "## Suggested doc structure",
        "",
        "1. Creating a key (keep).",
        "2. Authentication (fix the public/keyed split, identity endpoint).",
        "3. Rate limiting (keep).",
        "4. Permissions (add the operation mapping and clarifications).",
        "5. Endpoints (replace the devtools paragraph with the generated OpenAPI).",
        "6. Errors (keep the table, add the envelope and trace id).",
        "7. Examples (fix `/v1`, add one write example with a scope).",
        "8. Changelog / version (new; link the generated reference version).",
        "",
        "No upstream file was changed. This proposal is a working document for review.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    args = sys.argv[1:]
    unknown = [arg for arg in args if arg != "--check"]
    if unknown:
        print(f"unknown argument(s): {', '.join(unknown)}", file=sys.stderr)
        print("usage: build_official_coverage.py [--check]", file=sys.stderr)
        return 2
    check = "--check" in args
    catalog, official = load()
    outputs = {
        COVERAGE: build_coverage(catalog, official),
        UPDATE: build_update(catalog, official),
    }
    failed = False
    for path, content in outputs.items():
        if check:
            current = path.read_text(encoding="utf-8") if path.exists() else ""
            if current != content:
                print(f"stale: {path.relative_to(ROOT)}")
                failed = True
            else:
                print(f"up to date: {path.relative_to(ROOT)}")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
            print(f"wrote {path.relative_to(ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
