"""Compliance criteria resource."""

import json

from mcp_gaia_x.core.config import COMPLIANCE_PATH


def compliance_criteria() -> str:
    """Return the bundled, versioned compliance criteria document as JSON."""
    return json.dumps(json.loads(COMPLIANCE_PATH.read_text(encoding="utf-8")), ensure_ascii=False)
