"""Tests for validation explanation formatting."""

from mcp_gaia_x.tools.explanation import explain_validation_results


def test_explanation_reports_nonconformance_findings():
    finding = {"message": "A title is required."}
    result = explain_validation_results({"conforms": False, "findings": [finding]})

    assert "1 validation finding" in result["summary"]
    assert result["findings"] == [finding]


def test_explanation_reports_conformance():
    result = explain_validation_results({"conforms": True, "findings": []})

    assert "conforms" in result["summary"]
