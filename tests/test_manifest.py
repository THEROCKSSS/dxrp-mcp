"""The release manifest must track the code version and entry point."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from dxrp_mcp._version import __version__

MANIFEST = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))


def test_name_is_reverse_dns():
    # The registry preserves GitHub account casing in the namespace only; the
    # server-name segment is lowercase. Pin the exact name so a revert to the
    # rejected lowercase namespace cannot slip through.
    assert re.fullmatch(r"io\.github\.[A-Za-z0-9-]+/[a-z0-9][a-z0-9._-]*", MANIFEST["name"])
    assert MANIFEST["name"] == "io.github.THEROCKSSS/dxrp-mcp"


def test_readme_marker_matches_manifest():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    marker = re.search(r"<!--\s*mcp-name:\s*(\S+)\s*-->", readme)
    assert marker and marker.group(1) == MANIFEST["name"]


def test_version_tracks_the_package():
    assert MANIFEST["version"] == __version__
    assert MANIFEST["packages"] and all(
        package["version"] == __version__ for package in MANIFEST["packages"]
    )
    plugin = json.loads((ROOT / "integrations/hermes/plugin.json").read_text(encoding="utf-8"))
    assert plugin["version"] == __version__


def test_install_docs_pin_current_version():
    paths = [
        ROOT / "README.md",
        ROOT / "docs/plugin/index.html",
        ROOT / "integrations/hermes/README.md",
        *sorted((ROOT / "docs/install").glob("*.md")),
    ]
    for path in paths:
        text = path.read_text(encoding="utf-8")
        patterns = [
            r"dxrp[-_]mcp(?:==|-)(\d+\.\d+\.\d+)",
            r"pypi\.org/project/dxrp-mcp/(\d+\.\d+\.\d+)",
            r"<code>dxrp-mcp</code>\s*(\d+\.\d+\.\d+)",
        ]
        matches = [version for pattern in patterns for version in re.findall(pattern, text)]
        assert matches, f"no pinned dxrp-mcp version in {path.relative_to(ROOT)}"
        assert all(version == __version__ for version in matches), path.relative_to(ROOT)


def test_package_is_pypi_stdio_with_required_env():
    package = MANIFEST["packages"][0]
    assert package["registryType"] == "pypi"
    assert package["identifier"] == "dxrp-mcp"
    assert package["transport"] == {"type": "stdio"}
    env = {item["name"]: item for item in package["environmentVariables"]}
    assert set(env) == {"DXRP_API_KEY", "DXRP_TENANT"}
    assert env["DXRP_API_KEY"]["isSecret"] is True
    assert env["DXRP_TENANT"]["isRequired"] is True
