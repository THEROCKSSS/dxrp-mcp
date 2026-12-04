#!/usr/bin/env python3
"""Generate the searchable HTML tool map from the catalog.

    docs/map/index.html

One self-contained page: search, group filter, read/write and session-only
badges, every one of the 333 tools. Deterministic; `--check` catches drift.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "spec" / "tools.json"
TARGET = ROOT / "docs" / "map" / "index.html"

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DXRP API as MCP tools</title>
<style>
  :root {
    --bg: #0f1420; --panel: #151c2b; --ink: #e6ebf5; --dim: #8b96ad;
    --faint: #4a5568; --read: #3ddc84; --write: #ff8a1f; --line: #263043;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: var(--bg); color: var(--ink);
    font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  }
  .wrap { max-width: 1180px; margin: 0 auto; padding: 34px 24px 80px; }
  header { border-bottom: 1px solid var(--line); padding-bottom: 22px; margin-bottom: 22px; }
  h1 { margin: 0 0 8px; font-size: clamp(26px, 4vw, 40px); letter-spacing: -.02em; }
  .lede { margin: 0; color: var(--dim); font-size: 15px; max-width: 70ch; line-height: 1.5; }
  .stats { display: flex; gap: 20px; margin-top: 16px; font-family: ui-monospace, Menlo, monospace;
           font-size: 12px; color: var(--dim); flex-wrap: wrap; }
  .stats span { white-space: nowrap; }
  .stats b { color: var(--ink); font-weight: 700; }
  .controls { display: flex; gap: 10px; align-items: center; margin: 0 0 18px; flex-wrap: wrap; }
  input, select {
    background: var(--panel); color: var(--ink); border: 1px solid var(--line);
    border-radius: 6px; padding: 10px 12px; font: inherit; font-size: 14px;
  }
  input { flex: 1 1 280px; min-width: 0; }
  input:focus, select:focus { outline: 2px solid var(--write); outline-offset: 1px; }
  .count { margin-left: auto; color: var(--dim); font-family: ui-monospace, Menlo, monospace;
           font-size: 12px; white-space: nowrap; }
  section { margin: 26px 0 0; }
  h2 { font-size: 16px; margin: 0 0 10px; display: flex; align-items: baseline; gap: 10px; }
  h2 .slug { color: var(--faint); font-family: ui-monospace, Menlo, monospace;
             font-size: 11px; font-weight: 400; }
  .rows { border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }
  .row {
    display: grid; grid-template-columns: minmax(220px, 1.4fr) 62px minmax(200px, 1.2fr) 1fr;
    gap: 12px; padding: 9px 12px; border-top: 1px solid var(--line);
    font-size: 12.5px; align-items: center;
  }
  .row:first-child { border-top: 0; }
  .row:hover { background: #192233; }
  .name { font-family: ui-monospace, Menlo, monospace; overflow: hidden; text-overflow: ellipsis; }
  .verb { font-family: ui-monospace, Menlo, monospace; font-size: 11px; font-weight: 700; }
  .read { color: var(--read); }
  .write { color: var(--write); }
  .path { font-family: ui-monospace, Menlo, monospace; color: var(--dim); overflow: hidden;
          text-overflow: ellipsis; white-space: nowrap; }
  .scope { color: var(--faint); font-family: ui-monospace, Menlo, monospace; font-size: 11px;
           text-align: right; }
  .flag { display: inline-block; margin-left: 6px; border: 1px solid var(--write);
          color: var(--write); border-radius: 4px; padding: 1px 4px; font-size: 9px;
          vertical-align: 1px; }
  .empty { color: var(--dim); padding: 24px 0; }
  footer { margin-top: 28px; color: var(--faint); font-family: ui-monospace, Menlo, monospace;
           font-size: 11px; line-height: 1.7; }
  a { color: var(--write); }
  @media (max-width: 720px) {
    .wrap { padding: 22px 14px 60px; }
    .count { margin-left: 0; }
    .row { grid-template-columns: 1fr 48px; grid-template-areas: "name verb" "path scope";
           row-gap: 4px; padding: 10px 12px; }
    .name { grid-area: name; } .verb { grid-area: verb; text-align: right; }
    .path { grid-area: path; } .scope { grid-area: scope; }
  }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>The whole DXRP API, as agent tools</h1>
    <p class="lede">Every operation is one MCP tool. Read-only is the default; writes appear only
    with <code>--allow-writes</code> and still need <code>confirm=true</code>. Session-only
    operations need a portal cookie, not an API key.</p>
    <div class="stats" id="stats"></div>
  </header>
  <div class="controls">
    <input id="q" type="search" placeholder="Filter by tool, path or scope" aria-label="Filter tools">
    <select id="group" aria-label="Filter by group"><option value="">All groups</option></select>
    <select id="access" aria-label="Filter by access">
      <option value="">Read + write</option>
      <option value="read">Read only</option>
      <option value="write">Write only</option>
    </select>
    <span class="count" id="count"></span>
  </div>
  <main id="list"></main>
  <footer>
    Generated from <code>spec/tools.json</code> by <code>tools/build_map.py</code>.
    Companion SVGs: <a href="../../assets/endpoint-map.svg">endpoint map</a>,
    <a href="../../assets/endpoint-index.svg">full index</a>,
    <a href="../../assets/architecture.svg">architecture</a>.
  </footer>
</div>
<script id="catalog" type="application/json">__DATA__</script>
<script>
(() => {
  const data = JSON.parse(document.getElementById("catalog").textContent);
  const all = [];
  for (const g of data.groups) {
    for (const t of g.tools) all.push({...t, group: g.name, slug: g.slug});
  }
  const q = document.getElementById("q");
  const group = document.getElementById("group");
  const access = document.getElementById("access");
  const count = document.getElementById("count");
  const list = document.getElementById("list");
  const stats = document.getElementById("stats");

  stats.innerHTML = `<span><b>${data.totals.tools}</b> tools</span>` +
    `<span><b>${data.totals.read}</b> read</span>` +
    `<span><b>${data.totals.write}</b> write</span>` +
    `<span><b>${data.totals.verified}</b> verified live</span>` +
    `<span><b>${data.totals.session_only}</b> session-only</span>`;

  for (const g of data.groups) {
    const o = document.createElement("option");
    o.value = g.slug; o.textContent = `${g.name} (${g.tools.length})`;
    group.appendChild(o);
  }

  function render() {
    const term = q.value.trim().toLowerCase();
    const gs = group.value;
    const ac = access.value;
    const rows = all.filter(t => {
      if (gs && t.slug !== gs) return false;
      if (ac && t.access !== ac) return false;
      if (!term) return true;
      return `${t.name} ${t.path} ${t.scope ?? ""} ${t.group}`.toLowerCase().includes(term);
    });
    count.textContent = `${rows.length} of ${all.length}`;
    list.replaceChildren();
    if (!rows.length) {
      const p = document.createElement("p");
      p.className = "empty"; p.textContent = "No tools match that filter.";
      list.appendChild(p);
      return;
    }
    for (const g of data.groups) {
      const inGroup = rows.filter(t => t.slug === g.slug);
      if (!inGroup.length) continue;
      const section = document.createElement("section");
      section.id = `g-${g.slug}`;
      const h = document.createElement("h2");
      h.textContent = g.name;
      const slug = document.createElement("span");
      slug.className = "slug"; slug.textContent = `${g.slug} · ${inGroup.length}`;
      h.appendChild(slug);
      section.appendChild(h);
      const box = document.createElement("div");
      box.className = "rows";
      for (const t of inGroup) {
        const row = document.createElement("div");
        row.className = "row";
        const name = document.createElement("div");
        name.className = "name"; name.textContent = t.name; name.title = t.name;
        if (t.session_only) {
          const flag = document.createElement("span");
          flag.className = "flag"; flag.textContent = "SESSION";
          name.appendChild(flag);
        }
        const verb = document.createElement("div");
        verb.className = "verb " + (t.access === "read" ? "read" : "write");
        verb.textContent = t.verb;
        const path = document.createElement("div");
        path.className = "path"; path.textContent = t.path; path.title = t.path;
        const scope = document.createElement("div");
        scope.className = "scope";
        scope.textContent = t.scope === null ? "scope unknown" : (t.scope || "public");
        scope.title = scope.textContent;
        row.append(name, verb, path, scope);
        box.appendChild(row);
      }
      section.appendChild(box);
      list.appendChild(section);
    }
  }

  q.addEventListener("input", render);
  group.addEventListener("change", render);
  access.addEventListener("change", render);
  render();
})();
</script>
</body>
</html>
"""


def render(catalog: dict) -> str:
    data = json.dumps(catalog, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return TEMPLATE.replace("__DATA__", data)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    catalog = json.loads(TOOLS.read_text(encoding="utf-8"))
    text = render(catalog)
    if "--check" in argv:
        if not TARGET.is_file() or TARGET.read_text(encoding="utf-8") != text:
            print("docs/map/index.html is stale; run: python tools/build_map.py")
            return 1
        print("tool map is up to date")
        return 0
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(text, encoding="utf-8")
    print(f"wrote {TARGET.relative_to(ROOT)} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
