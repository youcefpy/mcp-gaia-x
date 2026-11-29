"""Gaia-X validation MCP server package."""


def main() -> None:
    """Run the MCP server over streamable HTTP."""
    from mcp_gaia_x.server import mcp

    mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)
