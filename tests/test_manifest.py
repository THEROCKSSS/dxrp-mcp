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
        *sorted((ROOT / "docs/install").rglob("*.md")),
    ]
    patterns = [
        r"dxrp[-_]mcp\s*(?:==|>=|<=|~=|-)\s*(\d+\.\d+\.\d+(?:[a-zA-Z][a-zA-Z0-9]*\d*)?(?:\.[a-zA-Z0-9]+)*)",
        r"pypi\.org/project/dxrp-mcp/(\d+\.\d+\.\d+(?:[a-zA-Z][a-zA-Z0-9]*\d*)?(?:\.[a-zA-Z0-9]+)*)",
        r"<code>dxrp-mcp</code>\s*(\d+\.\d+\.\d+(?:[a-zA-Z][a-zA-Z0-9]*\d*)?(?:\.[a-zA-Z0-9]+)*)",
    ]
    for path in paths:
        text = path.read_text(encoding="utf-8")
        stale = []
        for pattern in patterns:
            for match in re.finditer(pattern, text):
                if match.group(1) != __version__:
                    line = text[: match.start()].count("\n") + 1
                    stale.append(f"{path.relative_to(ROOT)}:{line} pins {match.group(1)}")
        assert not stale, "; ".join(stale)
    # The documented commands must name the current release, not just any pin.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"uvx --from dxrp-mcp=={__version__}" in readme
    plugin_docs = (ROOT / "docs/plugin/index.html").read_text(encoding="utf-8")
    plugin_readme = (ROOT / "integrations/hermes/README.md").read_text(encoding="utf-8")
    assert f"uv tool install dxrp-mcp=={__version__}" in plugin_docs
    assert f"uv tool install dxrp-mcp=={__version__}" in plugin_readme


def test_package_is_pypi_stdio_with_required_env():
    package = MANIFEST["packages"][0]
    assert package["registryType"] == "pypi"
    assert package["identifier"] == "dxrp-mcp"
    assert package["transport"] == {"type": "stdio"}
    env = {item["name"]: item for item in package["environmentVariables"]}
    assert set(env) == {"DXRP_API_KEY", "DXRP_TENANT"}
    assert env["DXRP_API_KEY"]["isSecret"] is True
    assert env["DXRP_TENANT"]["isRequired"] is True
