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

# tag -> (read scope, write scope). Best-effort from the public scope list; a
# per-operation map replaces this once the MCP server enforces scopes itself.
TAG_SCOPE: dict[str, tuple[str, str]] = {
    "players": ("players.view", "player.notes.manage"),
    "playersPlatform": ("players.view", "players.view"),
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
    "factions": ("factions.view", "factions.view"),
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

# Per-operation scope overrides, where one tag's write scope is not one value.
OP_SCOPE = {
    "sanction_player": "sanctions.issue",
    "update_flags": "sanctions.issue",
    "pardon": "sanctions.pardon",
    "expire": "sanctions.pardon",
}


def build() -> dict:
    inv = json.loads(INV.read_text(encoding="utf-8"))
    probes = json.loads(PROBES.read_text(encoding="utf-8")) if PROBES.exists() else {"results": []}
    probe_by_op = {p["operation_id"]: p for p in probes.get("results", [])}

    unmapped = sorted({o["tag"] for o in inv["operations"]} - set(GROUPS))
    if unmapped:
        raise SystemExit(f"unmapped tags, add them to GROUPS: {unmapped}")

    groups: dict[str, dict] = {}
    used_names: set[str] = set()
    for op in inv["operations"]:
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
        is_read = op["verb"] in READ_ONLY
        name, _fallback = tool_name(op["tag"], op["operation_id"])
        if name in used_names:
            name = path_name(op["tag"], op["verb"], op["path"])
        n = 2
        while name in used_names:
            name = path_name(op["tag"], op["verb"], op["path"]) + f"_{n}"
            n += 1
        used_names.add(name)
        op_suffix = op["operation_id"].split("V1_")[-1]
        op_suffix = re.sub(r"(?<!^)(?=[A-Z])", "_", op_suffix).lower()
        op_suffix = re.sub(r"_?\d+$", "", op_suffix)
        tool = {
            "name": name,
            "operation_id": op["operation_id"],
            "verb": op["verb"],
            "path": op["path"],
            "tag": op["tag"],
            "access": "read" if is_read else "write",
            "scope": read_scope if is_read else OP_SCOPE.get(op_suffix, write_scope),
            "verified": status == 200,
            "observed_status": status,
            "session_only": status == 401,
        }
        g["tools"].append(tool)
        g["read" if is_read else "write"] += 1
        if tool["verified"]:
            g["verified"] += 1
        if tool["session_only"]:
            g["session_only"] += 1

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
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_bundle": inv["source"]["bundle"],
        "naming": "one tool per API operation: dxrp_<tag>_<operation>",
        "totals": totals,
        "groups": ordered,
    }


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
  td.name {{ color: var(--ink); }}
  td.path {{ color: var(--ink-dim); }}
  .v {{ color: var(--read); }}
  .u {{ color: var(--ink-faint); }}
  .s {{ color: var(--accent); }}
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
    <code>session</code> = the operation needs a portal session cookie, not an API key.
    Counts and rows are generated by <code>tools/build_catalog.py</code>; edit the mapping there,
    never this page.
  </footer>
</div>
<script>
  const q = document.getElementById('q');
  const hint = document.getElementById('hint');
  const groups = [...document.querySelectorAll('.group')];
  const rows = [...document.querySelectorAll('tbody tr')];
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
      if (term) g.open = visible > 0;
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
            if t["verified"]:
                state = '<span class="v">verified</span>'
            elif t["session_only"]:
                state = '<span class="s">session only</span>'
            else:
                state = '<span class="u">not probed</span>'
            rows.append(
                "<tr>"
                f'<td class="name">{html.escape(t["name"])}</td>'
                f'<td class="method">{t["verb"]}</td>'
                f'<td class="path">{html.escape(t["path"])}</td>'
                f'<td>{html.escape(t["scope"] or "—")}</td>'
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
