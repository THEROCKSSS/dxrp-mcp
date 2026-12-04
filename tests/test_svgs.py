"""Property checks for the generated tool treemap."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "spec" / "tools.json"
_spec = importlib.util.spec_from_file_location("build_svgs", ROOT / "tools" / "build_svgs.py")
assert _spec and _spec.loader
_build_svgs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_build_svgs)
_row_layout = _build_svgs._row_layout


def _groups() -> list[dict]:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return sorted(catalog["groups"], key=lambda group: len(group["tools"]), reverse=True)


def test_treemap_area_is_monotone_with_tool_count() -> None:
    groups = _groups()
    rects = _row_layout(groups, 30, 112, 900, 356)
    assert len(rects) == 10
    inset = _build_svgs.TILE_INSET
    areas = [
        (rects[group["slug"]][2] - 2 * inset) * (rects[group["slug"]][3] - 2 * inset)
        for group in groups
    ]
    assert areas == sorted(areas, reverse=True), "bigger drawn tile must mean more tools"


def test_treemap_tiles_stay_inside_the_canvas_and_do_not_overlap() -> None:
    rects = list(_row_layout(_groups(), 30, 112, 900, 356).values())
    for x, y, w, h in rects:
        assert x >= 30 and y >= 112
        assert x + w <= 930.1 and y + h <= 468.1
    for index, (ax, ay, aw, ah) in enumerate(rects):
        for bx, by, bw, bh in rects[index + 1 :]:
            overlap_x = min(ax + aw, bx + bw) - max(ax, bx)
            overlap_y = min(ay + ah, by + bh) - max(ay, by)
            assert overlap_x <= 0.01 or overlap_y <= 0.01, "tiles overlap"
