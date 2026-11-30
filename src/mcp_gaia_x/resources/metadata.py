"""Project metadata resource."""

from mcp_gaia_x.core.config import COMPLIANCE_VERSION, SHAPES_VERSION


def metadata() -> dict[str, str]:
    """Return the server name and active criteria and shapes versions."""
    return {
        "name": "mcp-gaia-x",
        "compliance_version": COMPLIANCE_VERSION,
        "shapes_version": SHAPES_VERSION,
    }
