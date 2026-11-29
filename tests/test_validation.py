"""Tests for the JSON-LD validation pipeline."""

import json
from pathlib import Path

from mcp_gaia_x.tools.validation import validate_self_description

ROOT = Path(__file__).resolve().parents[1]


def test_example_documents_match_expected_conformance():
    outcomes = {}
    for name in ("valid", "invalid"):
        document = json.loads((ROOT / "examples" / f"{name}.jsonld").read_text(encoding="utf-8"))
        outcomes[name] = validate_self_description(document)["conforms"]

    assert outcomes == {"valid": True, "invalid": False}
