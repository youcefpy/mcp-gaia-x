"""Project metadata resource."""

from mcp_gaia_x.core.config import COMPLIANCE_VERSION, SHAPES_VERSION


def metadata() -> dict[str, str]:
    return {
        "name": "mcp-gaia-x",
        "compliance_version": COMPLIANCE_VERSION,
        "shapes_version": SHAPES_VERSION,
    }
