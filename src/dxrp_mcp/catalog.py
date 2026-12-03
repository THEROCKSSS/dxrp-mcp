"""Tool definitions built from the generated catalog.

One MCP tool per API operation. The catalog (`spec/tools.json`) carries the
name, verb, path, group and scope; the inventory (`spec/inventory.json`) carries
the parameters; `spec/client_map.json` maps an operation id to the generated
client function.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent
SPEC = ROOT / "spec"

READ_ONLY = "read"


def _snake(name: str) -> str:
    import re

    s = re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()
    s = re.sub(r"[^a-z0-9_]", "_", s)
    return re.sub(r"_+", "_", s).strip("_")


class Catalog:
    def __init__(self) -> None:
        self.tools_spec = json.loads((SPEC / "tools.json").read_text(encoding="utf-8"))
        self.inventory = json.loads((SPEC / "inventory.json").read_text(encoding="utf-8"))
        self.client_map: dict[str, str] = json.loads(
            (SPEC / "client_map.json").read_text(encoding="utf-8")
        )
        self.params: dict[str, list[dict]] = {
            op["operation_id"]: op["parameters"] for op in self.inventory["operations"]
        }
        self._by_name: dict[str, dict] = {}
        for group in self.tools_spec["groups"]:
            for tool in group["tools"]:
                tool["group"] = group["name"]
                tool["group_slug"] = group["slug"]
                self._by_name[tool["name"]] = tool

    # -- lookups --------------------------------------------------------

    def all(self) -> list[dict]:
        return list(self._by_name.values())

    def get(self, name: str) -> dict | None:
        return self._by_name.get(name)

    def visible(
        self,
        granted_scopes: set[str] | None,
        read_only: bool = False,
        include_session_only: bool = False,
        allow_unverified_scopes: bool = False,
    ) -> list[dict]:
        """Tools this key may use.

        `granted_scopes=None` means "offline catalog mode" (no gating). A live
        server always passes a real set, so an API that reports no permissions
        cannot silently turn gating off.
        """
        out = []
        for tool in self.all():
            if read_only and tool["access"] != READ_ONLY:
                continue
            if tool.get("session_only") and not include_session_only:
                continue
            if (
                tool["access"] != READ_ONLY
                and tool["scope"] is None
                and not allow_unverified_scopes
            ):
                continue
            if granted_scopes is not None and tool["scope"] and tool["scope"] not in granted_scopes:
                continue
            out.append(tool)
        return out

    # -- schema ---------------------------------------------------------

    def input_schema(self, tool: dict) -> dict:
        props: dict[str, Any] = {}
        required: list[str] = []
        for p in self.params.get(tool["operation_id"], []):
            key = _snake(p["name"])
            if p["in"] == "body":
                props["body"] = {
                    "type": "object",
                    "description": "JSON request body for this operation",
                }
                required.append("body")
            elif p["in"] == "path":
                props[key] = {"type": "string", "description": f"Path parameter {p['name']}"}
                required.append(key)
            else:
                props[key] = {
                    "type": "array" if p.get("array") else "string",
                    "description": f"Query parameter {p['name']}",
                }
        if tool["access"] != READ_ONLY:
            props["confirm"] = {
                "type": "boolean",
                "description": "Must be true to actually send this write. Without it the call is refused.",
                "default": False,
            }
            props["dry_run"] = {
                "type": "boolean",
                "description": "Return the request that would be sent, without sending it.",
                "default": False,
            }
            required.append("confirm")
        return {"type": "object", "properties": props, "required": required}

    def describe(self, tool: dict) -> dict:
        verb = tool["verb"]
        if tool["scope"] is None:
            scope = "unverified (not listed by default)"
        elif tool["scope"] == "":
            scope = "public (no auth)"
        else:
            scope = tool["scope"]
        return {
            "name": tool["name"],
            "description": (
                f"{verb} {tool['path']} — {tool['group']}. "
                f"{'Read' if tool['access'] == READ_ONLY else 'Write'} operation, scope: {scope}."
            ),
            "inputSchema": self.input_schema(tool),
            "annotations": {
                "readOnlyHint": tool["access"] == READ_ONLY,
                "destructiveHint": tool["access"] != READ_ONLY,
                "title": f"{verb} {tool['path']}",
            },
        }
