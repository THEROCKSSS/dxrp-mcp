"""Single source of truth for the package version.

`pyproject.toml` reads this file through hatchling, and the MCP server reports
the same value in `serverInfo`.
"""

__version__ = "0.2.0"
