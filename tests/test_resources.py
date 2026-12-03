"""Tests for bundled MCP resources."""

import json
from unittest.mock import patch

import pytest

from mcp_gaia_x.resources.compliance import compliance_criteria
from mcp_gaia_x.resources.metadata import metadata
from mcp_gaia_x.resources.shapes import shacl_shapes
from mcp_gaia_x.models.criteria import GaiaXAssessmentMethod, GaiaXCriterion

# The criteria resource currently loads its cloud criteria at import time.
# Keep this test module independent of network availability.
from mcp_gaia_x.services import criteria_loader

with (
    patch.object(criteria_loader, "load_cloud_criteria", return_value=[]),
    patch.object(criteria_loader, "load_assessment_method_criterion", return_value=[]),
):
    from mcp_gaia_x.resources import criteria as criteria_resource


def test_compliance_resource_is_json():
    assert json.loads(compliance_criteria())["version"] == "4.0.0"


def test_shapes_resource_contains_shape():
    assert "SelfDescriptionShape" in shacl_shapes()


def test_metadata_reports_versions():
    assert metadata()["shapes_version"] == "2.5.0"


def test_compliance_resource_returns_the_bundled_document():
    from mcp_gaia_x.core.config import COMPLIANCE_PATH

    assert json.loads(compliance_criteria()) == json.loads(COMPLIANCE_PATH.read_text(encoding="utf-8"))


def test_shapes_resource_returns_the_bundled_turtle():
    from mcp_gaia_x.core.config import SHAPES_PATH

    assert shacl_shapes() == SHAPES_PATH.read_text(encoding="utf-8")


def test_metadata_includes_all_resource_versions():
    result = metadata()
    assert result["name"] == "mcp-gaia-x"
    assert result["compliance_version"] == "4.0.0"
    assert set(result) == {"name", "compliance_version", "shapes_version"}


def test_cloud_criteria_resources(monkeypatch):
    first = GaiaXCriterion(id="cloud-1", criterion="Cloud criterion")
    monkeypatch.setattr(criteria_resource, "criteria", [first])
    monkeypatch.setattr(criteria_resource, "criteria_by_id", {first.id: first})

    assert criteria_resource.get_all_criteria_cloud_services() == [first.model_dump()]
    assert criteria_resource.get_criterion_cloud_services(first.id) == first.model_dump()
    assert criteria_resource.get_criterion_cloud_services("missing") is None


@pytest.mark.parametrize(("list_name", "one_name", "loader_name", "identifier"), [
    ("get_all_criteria_data_exchange_services", "get_criterion_data_exchange_services", "load_data_exchenge_criteria", "exchange"),
    ("get_all_criteria_digital_services", "get_criterion_digital_services", "load_digital_services_criteria", "digital"),
    ("get_all_criteria_participant", "get_criterion_participant", "load_criteria_participent", "participant"),
])
def test_criteria_list_and_item_resources(monkeypatch, list_name, one_name, loader_name, identifier):
    criterion = GaiaXCriterion(id=identifier, criterion="Published criterion")
    monkeypatch.setattr(criteria_resource, loader_name, lambda: [criterion])

    assert getattr(criteria_resource, list_name)() == [criterion.model_dump()]
    assert getattr(criteria_resource, one_name)(identifier) == criterion.model_dump()
    assert getattr(criteria_resource, one_name)("missing") is None


def test_assessment_method_resources(monkeypatch):
    method = GaiaXAssessmentMethod(assessment="Assessment of Declaration", description="Describe it")
    monkeypatch.setattr(criteria_resource, "assessment_method_criterion", [method])
    monkeypatch.setattr(criteria_resource, "assessment_criteria_by_assessment", {method.assessment: method})

    assert criteria_resource.get_all_criteria_assessment_method() == [method.model_dump()]
    assert criteria_resource.get_criteria_assessment_method(method.assessment) == method.model_dump()
    assert criteria_resource.get_criteria_assessment_method("missing") is None
