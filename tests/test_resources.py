"""Tests for bundled MCP resources."""

import json

from mcp_gaia_x.resources.compliance import compliance_criteria
from mcp_gaia_x.resources.metadata import metadata
from mcp_gaia_x.resources.shapes import shacl_shapes


def test_compliance_resource_is_json():
    assert json.loads(compliance_criteria())["version"] == "4.0.0"


def test_shapes_resource_contains_shape():
    assert "SelfDescriptionShape" in shacl_shapes()


def test_metadata_reports_versions():
    assert metadata()["shapes_version"] == "2.5.0"
