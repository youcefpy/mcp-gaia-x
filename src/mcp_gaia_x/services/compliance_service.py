"""Load the bundled compliance criteria."""

import json
from typing import Any

from mcp_gaia_x.core.config import COMPLIANCE_PATH


def load_criteria() -> dict[str, Any]:
    """Return the versioned criteria document."""
    with COMPLIANCE_PATH.open(encoding="utf-8") as criteria_file:
        return json.load(criteria_file)
