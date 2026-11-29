"""Expose the active SHACL shape graph as Turtle."""

from mcp_gaia_x.core.config import SHAPES_PATH


def shacl_shapes() -> str:
    return SHAPES_PATH.read_text(encoding="utf-8")
