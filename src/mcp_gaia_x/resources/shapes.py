"""Expose the active SHACL shape graph as Turtle."""

from mcp_gaia_x.core.config import SHAPES_PATH


def shacl_shapes() -> str:
    """Return the active SHACL shapes in Turtle format."""
    return SHAPES_PATH.read_text(encoding="utf-8")
