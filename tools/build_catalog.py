#!/usr/bin/env python3
"""Build the tool catalog: what an agent can call on the DXRP API.

Every API operation becomes exactly one MCP tool. The catalog groups the 333
operations into domains a human names out loud — players, moderation, money,
servers, content — and publishes two artefacts:

    spec/tools.json        machine-readable catalog (the MCP server builds from it)
    docs/tools/index.html  one self-contained page: counts per domain, searchable

Usage:
    python tools/build_catalog.py
"""

from __future__ import annotations

import html
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INV = ROOT / "spec" / "inventory.json"
PROBES = ROOT / "spec" / "probes.json"
OUT_JSON = ROOT / "spec" / "tools.json"
OUT_HTML = ROOT / "docs" / "tools" / "index.html"

# tag -> (group slug, group name, blurb)
GROUPS: dict[str, tuple[str, str, str]] = {
    "players": ("players", "Players", "Rosters, profiles, alts, notes, balance and level"),
    "playersPlatform": ("players", "Players", "Rosters, profiles, alts, notes, balance and level"),
    "sanctions": ("moderation", "Moderation", "Sanctions, pardons, staff ranks and audit logs"),
    "sanctionsPlatform": ("moderation", "Moderation", "Sanctions, pardons, staff ranks and audit logs"),
    "ranks": ("moderation", "Moderation", "Sanctions, pardons, staff ranks and audit logs"),
    "logs": ("moderation", "Moderation", "Sanctions, pardons, staff ranks and audit logs"),
    "servers": ("servers", "Servers", "Server inventory, restart, broadcast, snapshots"),
    "backups": ("servers", "Servers", "Server inventory, restart, broadcast, snapshots"),
    "dashboard": ("servers", "Servers", "Server inventory, restart, broadcast, snapshots"),
    "store": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "products": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "billing": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "billingPlatform": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "billingAdministration": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "payout": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "monetization": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "coupons": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "entitlements": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "entitlementsPlatform": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "entitlementsAdministration": ("economy", "Money", "Store, products, billing, payouts, coupons"),
    "factions": ("factions", "Factions", "Faction membership, treasury, upgrades"),
    "maps": ("world", "World content", "Maps, game modes and rulesets"),
    "gameModes": ("world", "World content", "Maps, game modes and rulesets"),
    "rulesets": ("world", "World content", "Maps, game modes and rulesets"),
    "items": ("items", "Items", "Item catalogue and per-player inventories"),
    "inventories": ("items", "Items", "Item catalogue and per-player inventories"),
    "packages": ("items", "Items", "Item catalogue and per-player inventories"),
    "addons": ("addons", "Addons and media", "Addons, revisions, media and published games"),
    "addonReviewsPlatform": ("addons", "Addons and media", "Addons, revisions, media and published games"),
    "mediaPlatform": ("addons", "Addons and media", "Addons, revisions, media and published games"),
    "mediaWeb": ("addons", "Addons and media", "Addons, revisions, media and published games"),
    "assets": ("addons", "Addons and media", "Addons, revisions, media and published games"),
    "assetRevisions": ("addons", "Addons and media", "Addons, revisions, media and published games"),
    "blobs": ("addons", "Addons and media", "Addons, revisions, media and published games"),
    "games": ("addons", "Addons and media", "Addons, revisions, media and published games"),
    "gameDependencies": ("addons", "Addons and media", "Addons, revisions, media and published games"),
    "feedback": ("addons", "Addons and media", "Addons, revisions, media and published games"),
    "administration": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "accountsAdministration": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "apiBansAdministration": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "apiKeys": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "apiKeysPlatform": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "cache": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "changelogAdministration": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "config": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "coreTenants": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "featureFlagsAdministration": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "notifications": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "notificationsPlatform": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "platformAudit": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "settings": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "storageAdministration": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "tenants": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "tenantsPlatform": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "identity": ("platform", "Network and platform", "Network settings, tenants, keys, cache, logs"),
    "public": ("public", "Public surface", "Unauthenticated reads: servers, leaderboards, MOTD"),
    "publicAssets": ("public", "Public surface", "Unauthenticated reads: servers, leaderboards, MOTD"),
    "publicChangelog": ("public", "Public surface", "Unauthenticated reads: servers, leaderboards, MOTD"),
    "publicGames": ("public", "Public surface", "Unauthenticated reads: servers, leaderboards, MOTD"),
}

# tag -> (read scope, write scope). A `None` write scope means the public scope
# table does not name one for that tag: the tool is emitted with `scope: null`
# and `scope_verified: false`, and the server hides it unless explicitly allowed.
TAG_SCOPE: dict[str, tuple[str, str | None]] = {
    "players": ("players.view", None),
    "playersPlatform": ("players.view", None),
    "sanctions": ("sanctions.view", "sanctions.issue"),
    "sanctionsPlatform": ("sanctions.view", "sanctions.issue"),
    "ranks": ("ranks.view", "ranks.edit"),
    "logs": ("audit.view", "audit.view"),
    "servers": ("servers.view", "servers.edit"),
    "backups": ("servers.view", "backups.manage"),
    "dashboard": ("portal.access", "portal.access"),
    "store": ("store.manage", "store.manage"),
    "products": ("store.manage", "store.manage"),
    "billing": ("store.manage", "store.manage"),
    "billingPlatform": ("store.manage", "store.manage"),
    "billingAdministration": ("store.manage", "store.manage"),
    "payout": ("store.manage", "store.manage"),
    "monetization": ("store.manage", "store.manage"),
    "coupons": ("store.manage", "store.manage"),
    "entitlements": ("store.manage", "store.manage"),
    "entitlementsPlatform": ("store.manage", "store.manage"),
    "entitlementsAdministration": ("store.manage", "store.manage"),
    "factions": ("factions.view", None),
    "maps": ("maps.view", "maps.edit"),
    "gameModes": ("gamemodes.view", "gamemodes.edit"),
    "rulesets": ("rulesets.view", "rulesets.edit"),
    "items": ("items.view", "items.manage"),
    "inventories": ("items.view", "items.manage"),
    "packages": ("items.view", "items.manage"),
    "addons": ("addons.view", "addons.edit"),
    "addonReviewsPlatform": ("addons.view", "addons.edit"),
    "mediaPlatform": ("portal.access", "portal.access"),
    "mediaWeb": ("portal.access", "portal.access"),
    "assets": ("addons.view", "addons.edit"),
    "assetRevisions": ("addons.view", "addons.edit"),
    "blobs": ("addons.edit", "addons.edit"),
    "games": ("addons.view", "addons.edit"),
    "gameDependencies": ("addons.view", "addons.edit"),
    "feedback": ("portal.access", "portal.access"),
    "administration": ("network.settings.edit", "network.settings.edit"),
    "accountsAdministration": ("network.settings.edit", "network.settings.edit"),
    "apiBansAdministration": ("network.settings.edit", "network.settings.edit"),
    "apiKeys": ("apikeys.manage", "apikeys.manage"),
    "apiKeysPlatform": ("apikeys.manage", "apikeys.manage"),
    "cache": ("network.settings.edit", "network.settings.edit"),
    "changelogAdministration": ("announcements.edit", "announcements.edit"),
    "config": ("portal.access", "portal.access"),
    "coreTenants": ("network.settings.edit", "network.settings.edit"),
    "featureFlagsAdministration": ("network.settings.edit", "network.settings.edit"),
    "notifications": ("portal.access", "portal.access"),
    "notificationsPlatform": ("portal.access", "portal.access"),
    "platformAudit": ("audit.view", "audit.view"),
    "settings": ("network.settings.edit", "network.settings.edit"),
    "storageAdministration": ("network.settings.edit", "network.settings.edit"),
    "tenants": ("network.settings.edit", "network.settings.edit"),
    "tenantsPlatform": ("network.settings.edit", "network.settings.edit"),
    "identity": ("portal.access", "portal.access"),
    "public": ("", ""),
    "publicAssets": ("", ""),
    "publicChangelog": ("", ""),
    "publicGames": ("", ""),
}

READ_ONLY = {"GET"}

if set(GROUPS) != set(TAG_SCOPE):
    raise SystemExit(
        "GROUPS and TAG_SCOPE disagree: "
        f"groups-only {sorted(set(GROUPS) - set(TAG_SCOPE))}, "
        f"scopes-only {sorted(set(TAG_SCOPE) - set(GROUPS))}"
    )


# Non-GET operations that only read or preview; they do not mutate state and do
# not need the write confirmation.
ACCESS_OVERRIDES: dict[str, str] = {
    "playersV1_GetAccountAge": "read",
    "inventoriesV1_BulkPreview": "read",
    "gameModesV1_PreviewAddonUpgrade": "read",
}


def snake(name: str) -> str:
    s = re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
    s = re.sub(r"[^a-z0-9_]", "_", s)
    return re.sub(r"_+", "_", s).strip("_")


def path_name(tag: str, verb: str, path: str) -> str:
    """Fallback name when two operations share a method name: use the path."""
    parts = [seg for seg in path.split("/") if seg and seg != "v1"]
    out = []
    for seg in parts:
        m = re.fullmatch(r"\{(.+?)\}", seg)
        if m:
            out.append("by_" + re.sub(r"(?<!^)(?=[A-Z])", "_", m.group(1)).lower())
        else:
            out.append(seg.replace("-", "_"))
    return f"dxrp_{tag.lower()}_{verb.lower()}_{'_'.join(out)}"


def tool_name(tag: str, operation_id: str) -> tuple[str, str]:
    """playersV1_GetAll -> dxrp_players_get_all.

    NSwag disambiguates overloads by appending a digit (`GetAllLogs2`); the digit
    is stripped from the readable name and only re-appended when the stripped
    name would collide with another tool in the catalog.
    """
    suffix = operation_id.split("V1_")[-1] if "V1_" in operation_id else operation_id
    snake = re.sub(r"(?<!^)(?=[A-Z])", "_", suffix).lower()
    base = re.sub(r"_?\d+$", "", snake)
    return f"dxrp_{tag.lower()}_{base}", f"dxrp_{tag.lower()}_{snake}"

# Per-operation scope overrides, keyed by operation id. These are the cases the
# public scope table names explicitly; everything else inherits the tag pair.
OP_SCOPE: dict[str, str] = {
    "playersV1_Get": "player.view",
    "playersV1_GetPlayersWithAlts": "player.alts.view",
    "playersV1_SetNotes": "player.notes.manage",
    "sanctionsV1_SanctionPlayer": "sanctions.issue",
    "sanctionsV1_UpdateFlags": "sanctions.issue",
    "sanctionsV1_Pardon": "sanctions.pardon",
    "sanctionsV1_Expire": "sanctions.pardon",
    "ranksV1_SetRanks": "ranks.assign",
    "serversV1_ClearSnapshot": "snapshots.manage",
    "serversV1_UploadSnapshot": "snapshots.manage",
}


def probe_state(status: int | None) -> str:
    """Every non-null status was probed; only `None` means we never asked."""
    if status is None:
        return "unprobed"
    return {
        200: "verified",
        401: "session_only",
        403: "denied",
        404: "not_found",
        500: "server_error",
    }.get(status, "probed_other")


def _generated_at(payload: dict) -> str:
    """Stable timestamp: honour SOURCE_DATE_EPOCH, else keep the old value when
    only the timestamp would change."""
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch:
        return datetime.fromtimestamp(int(epoch), timezone.utc).isoformat(timespec="seconds")
    if OUT_JSON.exists():
        try:
            old = json.loads(OUT_JSON.read_text(encoding="utf-8"))
            old_cmp = {k: v for k, v in old.items() if k != "generated_at"}
            new_cmp = {k: v for k, v in payload.items() if k != "generated_at"}
            if old_cmp == new_cmp and old.get("generated_at"):
                return old["generated_at"]
        except (ValueError, OSError):
            pass
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def build() -> dict:
    inv = json.loads(INV.read_text(encoding="utf-8"))
    probes = json.loads(PROBES.read_text(encoding="utf-8")) if PROBES.exists() else {"results": []}
    probe_by_op = {p["operation_id"]: p for p in probes.get("results", [])}

    unmapped = sorted({o["tag"] for o in inv["operations"]} - set(GROUPS))
    if unmapped:
        raise SystemExit(f"unmapped tags, add them to GROUPS: {unmapped}")

    groups: dict[str, dict] = {}
    used_names: set[str] = set()
    # Sorted by operation id so a collision suffix is reproducible regardless of
    # the order the inventory happens to list the operations in.
    for op in sorted(inv["operations"], key=lambda o: o["operation_id"]):
        slug, name, blurb = GROUPS[op["tag"]]
        read_scope, write_scope = TAG_SCOPE[op["tag"]]
        probe = probe_by_op.get(op["operation_id"], {})
        status = probe.get("status")
        g = groups.setdefault(
            slug,
            {
                "slug": slug,
                "name": name,
                "blurb": blurb,
                "tools": [],
                "read": 0,
                "write": 0,
                "verified": 0,
                "session_only": 0,
            },
        )
        is_read = op["verb"] in READ_ONLY or ACCESS_OVERRIDES.get(op["operation_id"]) == "read"
        name, _fallback = tool_name(op["tag"], op["operation_id"])
        if name in used_names:
            # Deterministic fallback: the NSwag digit stays in the name.
            name = f"dxrp_{op['tag'].lower()}_{snake(op['operation_id'].split('V1_')[-1])}"
        n = 2
        while name in used_names:
            base = f"dxrp_{op['tag'].lower()}_{snake(op['operation_id'].split('V1_')[-1])}"
            name = f"{base}_{n}"
            n += 1
        used_names.add(name)
        scope = OP_SCOPE.get(op["operation_id"], read_scope if is_read else write_scope)
        state = probe_state(status)
        tool = {
            "name": name,
            "operation_id": op["operation_id"],
            "verb": op["verb"],
            "path": op["path"],
            "tag": op["tag"],
            "access": "read" if is_read else "write",
            "scope": scope,
            "scope_verified": scope is not None,
            "verified": state == "verified",
            "observed_status": status,
            "probe_state": state,
            "session_only": state == "session_only",
        }
        g["tools"].append(tool)
        g["read" if is_read else "write"] += 1
        if tool["verified"]:
            g["verified"] += 1
        if tool["session_only"]:
            g["session_only"] += 1

    if len(used_names) != len(inv["operations"]):
        raise SystemExit(
            f"tool name collision: {len(used_names)} unique names for "
            f"{len(inv['operations'])} operations"
        )

    for g in groups.values():
        g["tools"].sort(key=lambda t: (t["path"], t["verb"]))

    ordered = sorted(
        groups.values(),
        key=lambda g: (-len(g["tools"]), g["name"]),
    )
    totals = {
        "tools": sum(len(g["tools"]) for g in ordered),
        "read": sum(g["read"] for g in ordered),
        "write": sum(g["write"] for g in ordered),
        "verified": sum(g["verified"] for g in ordered),
        "session_only": sum(g["session_only"] for g in ordered),
        "groups": len(ordered),
    }
    payload = {
        "generated_at": "",
        "source_bundle": inv["source"]["bundle"],
        "naming": "one tool per API operation: dxrp_<tag>_<operation>",
        "totals": totals,
        "groups": ordered,
    }
    payload["generated_at"] = _generated_at(payload)
    return payload


# ---------------------------------------------------------------- html

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DXRP MCP tool catalog</title>
<style>
  :root {{
    color-scheme: dark;
    --paper: #16140f;
    --panel: #1e1b15;
    --panel-2: #262219;
    --ink: #efe8db;
    --ink-dim: #b4a892;
    --ink-faint: #7d7364;
    --rule: #332e24;
    --accent: #d9a441;
    --accent-dim: #8a6a2b;
    --read: #7fb069;
    --write: #c9704a;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--paper);
    color: var(--ink);
    font: 15px/1.55 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  }}
  .wrap {{ max-width: 1100px; margin: 0 auto; padding: 40px 24px 72px; }}
  header.masthead {{ display: flex; flex-wrap: wrap; align-items: flex-end; gap: 24px; justify-content: space-between; }}
  h1 {{
    margin: 0;
    font-family: Georgia, "Times New Roman", serif;
    font-weight: 500;
    font-size: 40px;
    letter-spacing: -0.015em;
    line-height: 1.1;
  }}
  .sub {{ margin: 8px 0 0; color: var(--ink-dim); max-width: 52ch; }}
  .provenance {{ font-size: 12.5px; color: var(--ink-faint); text-align: right; }}
  .rule {{ height: 1px; background: var(--rule); margin: 28px 0 0; border: 0; }}

  .totals {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 1px; background: var(--rule); margin-top: 28px; }}
  .totals div {{ background: var(--panel); padding: 18px 20px; }}
  .totals .n {{ font-family: Georgia, serif; font-size: 34px; line-height: 1; }}
  .totals .k {{ margin-top: 6px; color: var(--ink-dim); font-size: 13px; }}

  .controls {{ display: flex; gap: 16px; align-items: center; margin: 32px 0 18px; flex-wrap: wrap; }}
  input[type=search] {{
    flex: 1 1 320px; min-width: 220px; padding: 10px 12px;
    background: var(--panel); color: var(--ink);
    border: 1px solid var(--rule); border-radius: 3px; font-size: 14px;
  }}
  input[type=search]:focus {{ outline: 2px solid var(--accent-dim); outline-offset: 1px; }}
  .hint {{ color: var(--ink-faint); font-size: 13px; }}

  .group {{ border-top: 1px solid var(--rule); }}
  .group:last-child {{ border-bottom: 1px solid var(--rule); }}
  .group > summary {{
    list-style: none; cursor: pointer; padding: 18px 4px;
    display: grid; grid-template-columns: 1fr auto auto 14px; gap: 18px; align-items: center;
  }}
  .group > summary::-webkit-details-marker {{ display: none; }}
  .group > summary:hover {{ background: var(--panel); }}
  .gname {{ font-size: 17px; }}
  .gblurb {{ color: var(--ink-dim); font-size: 13px; margin-top: 3px; }}
  .count {{ font-family: Georgia, serif; font-size: 26px; color: var(--accent); min-width: 3ch; text-align: right; }}
  .split {{ color: var(--ink-faint); font-size: 12.5px; text-align: right; min-width: 15ch; }}
  .bar {{ grid-column: 1 / -1; height: 4px; background: var(--panel-2); display: flex; }}
  .caret {{ width: 8px; height: 8px; border-right: 1.5px solid var(--ink-faint); border-bottom: 1.5px solid var(--ink-faint); transform: rotate(45deg); transition: none; }}
  .group[open] .caret {{ transform: rotate(225deg); }}
  .bar i {{ display: block; height: 100%; }}
  .bar .r {{ background: var(--read); }}
  .bar .w {{ background: var(--write); }}

  table {{ width: 100%; border-collapse: collapse; margin: 0 0 22px; }}
  th, td {{ text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--rule); font-size: 13.5px; vertical-align: top; }}
  th {{ color: var(--ink-faint); font-weight: 500; }}
  td.name {{ color: var(--ink); overflow-wrap: anywhere; }}
  td.path {{ color: var(--ink-dim); }}
  .v {{ color: var(--read); }}
  .u {{ color: var(--ink-faint); }}
  .s {{ color: var(--accent); }}
  .d {{ color: var(--write); }}
  .method {{ color: var(--ink-dim); }}
  .empty {{ padding: 22px 4px; color: var(--ink-faint); }}
  footer {{ margin-top: 40px; color: var(--ink-faint); font-size: 12.5px; }}
  footer code {{ color: var(--ink-dim); }}
  @media (max-width: 720px) {{
    h1 {{ font-size: 30px; }}
    .totals {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .totals div:last-child {{ grid-column: 1 / -1; }}
    .group > summary {{ grid-template-columns: 1fr auto; }}
    .split {{ display: none; }}
    td.path, th.path {{ display: none; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <header class="masthead">
    <div>
      <h1>DXRP MCP tool catalog</h1>
      <p class="sub">What an agent can call on the DXRP network API. One tool per API operation,
      grouped by the thing you would actually ask for.</p>
    </div>
    <div class="provenance">
      GENERATED FROM THE PORTAL BUNDLE<br>
      bundle <code>{bundle_name}</code><br>
      {generated}
    </div>
  </header>
  <hr class="rule">

  <section class="totals">
    <div><div class="n">{total}</div><div class="k">tools</div></div>
    <div><div class="n">{groups}</div><div class="k">groups</div></div>
    <div><div class="n">{read}</div><div class="k">read</div></div>
    <div><div class="n">{write}</div><div class="k">write</div></div>
    <div><div class="n">{verified}</div><div class="k">verified live</div></div>
  </section>

  <div class="controls">
    <input type="search" id="q" placeholder="Filter by tool, path or scope — try sanctions, balance, server" autocomplete="off">
    <span class="hint" id="hint"></span>
  </div>

  <main id="groups">
  {sections}
  </main>

  <footer>
    Bucket definitions: <code>read</code> = GET, <code>write</code> = POST/PUT/PATCH/DELETE.
    <code>verified live</code> = a probe answered <code>200</code> with a real key;
    <code>session only</code> = needs a portal session cookie, not an API key;
    <code>probed · denied/404/500</code> = the probe ran and the API answered that way;
    <code>not probed</code> = no probe was recorded.
    <code>unverified</code> = the public scope table does not name a scope; the MCP server
    hides that tool unless <code>--allow-unverified-scopes</code> is set.
    <code>public</code> = no auth is required.
    Counts and rows are generated by <code>tools/build_catalog.py</code>; edit the mapping there,
    never this page.
  </footer>
</div>
<script>
  const q = document.getElementById('q');
  const hint = document.getElementById('hint');
  const groups = [...document.querySelectorAll('.group')];
  function apply() {{
    const term = q.value.trim().toLowerCase();
    let shown = 0;
    groups.forEach(g => {{
      let visible = 0;
      g.querySelectorAll('tbody tr').forEach(tr => {{
        const hit = !term || tr.textContent.toLowerCase().includes(term);
        tr.style.display = hit ? '' : 'none';
        if (hit) visible++;
      }});
      const anyGroupHit = !term || visible > 0 || g.querySelector('summary').textContent.toLowerCase().includes(term);
      g.style.display = anyGroupHit ? '' : 'none';
      if (term) g.open = visible > 0; else g.open = false;
      shown += visible;
    }});
    hint.textContent = term ? shown + ' matching tools' : '';
  }}
  q.addEventListener('input', apply);
  apply();
</script>
</body>
</html>
"""


def render(catalog: dict) -> str:
    bundle = catalog["source_bundle"].rsplit("/", 1)[-1]
    sections = []
    for g in catalog["groups"]:
        total = len(g["tools"])
        r_pct = (g["read"] / total * 100) if total else 0
        rows = []
        for t in g["tools"]:
            label = {
                "verified": ("v", "verified"),
                "session_only": ("s", "session only"),
                "denied": ("d", "probed · denied"),
                "not_found": ("d", "probed · 404"),
                "server_error": ("d", "probed · 500"),
                "probed_other": ("d", f"probed · {t.get('observed_status')}"),
                "unprobed": ("u", "not probed"),
            }.get(t.get("probe_state", "unprobed"), ("u", "not probed"))
            state = f'<span class="{label[0]}">{html.escape(str(label[1]))}</span>'
            if t["scope"] is None:
                scope_label = "unverified"
            elif t["scope"] == "":
                scope_label = "public"
            else:
                scope_label = t["scope"]
            rows.append(
                "<tr>"
                f'<td class="name">{html.escape(t["name"])}</td>'
                f'<td class="method">{t["verb"]}</td>'
                f'<td class="path">{html.escape(t["path"])}</td>'
                f'<td>{html.escape(scope_label)}</td>'
                f'<td>{state}</td>'
                "</tr>"
            )
        sections.append(
            f'<details class="group">'
            f'<summary>'
            f'<div><div class="gname">{html.escape(g["name"])}</div>'
            f'<div class="gblurb">{html.escape(g["blurb"])}</div></div>'
            f'<div class="count">{total}</div>'
            f'<div class="split">{g["read"]} read · {g["write"]} write</div>'
            f'<span class="caret"></span>'
            f'<div class="bar"><i class="r" style="width:{r_pct:.1f}%"></i>'
            f'<i class="w" style="width:{100 - r_pct:.1f}%"></i></div>'
            f'</summary>'
            f'<table><thead><tr><th>Tool</th><th>Verb</th><th class="path">Path</th>'
            f'<th>Scope</th><th>State</th></tr></thead><tbody>{"".join(rows)}</tbody></table>'
            f'</details>'
        )

    t = catalog["totals"]
    return PAGE.format(
        bundle_name=html.escape(bundle),
        generated=catalog["generated_at"][:10],
        total=t["tools"],
        groups=t["groups"],
        read=t["read"],
        write=t["write"],
        verified=t["verified"],
        sections="\n".join(sections),
    )


def main() -> None:
    catalog = build()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(render(catalog), encoding="utf-8")
    t = catalog["totals"]
    print(f"tools: {t['tools']}  groups: {t['groups']}  read: {t['read']}  write: {t['write']}  verified: {t['verified']}")
    for g in catalog["groups"]:
        print(f"  {g['name']:24s} {len(g['tools']):3d}  ({g['read']} read / {g['write']} write)")
    print(f"wrote {OUT_JSON}")
    print(f"wrote {OUT_HTML}")


if __name__ == "__main__":
    main()
