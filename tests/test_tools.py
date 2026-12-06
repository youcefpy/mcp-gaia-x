"""Tests for validation explanation formatting."""

import asyncio
import json

import pytest

from mcp_gaia_x.tools.explanation import explain_validation_results


def test_explanation_reports_nonconformance_findings():
    finding = {"message": "A title is required."}
    result = explain_validation_results({"conforms": False, "findings": [finding]})

    assert "1 validation finding" in result["summary"]
    assert result["findings"] == [finding]


def test_explanation_reports_conformance():
    result = explain_validation_results({"conforms": True, "findings": []})

    assert "conforms" in result["summary"]


def test_explanation_defaults_missing_findings():
    result = explain_validation_results({"conforms": False})

    assert result["findings"] == []
    assert "0 validation finding" in result["summary"]


def test_explanation_preserves_findings_for_conforming_document():
    finding = {"message": "detail"}
    result = explain_validation_results({"conforms": True, "findings": [finding]})

    assert result["findings"] == [finding]


def test_analyze_service_tracks_status_counts_and_evidence(monkeypatch):
    from mcp_gaia_x.models.criteria import GaiaXCriterion
    from mcp_gaia_x.tools import analyze_service as analyze_module

    criteria = [
        GaiaXCriterion(id="one", criterion="First", proof_of_compliance="proof"),
        GaiaXCriterion(id="two", criterion="Second"),
        GaiaXCriterion(id="three", criterion="Third"),
    ]
    monkeypatch.setattr(analyze_module, "_REPORTS", {})
    report = analyze_module.analyze_service(
        {"name": "Example", "criteria": {
            "one": {"status": "COMPLIANT", "evidence": ["doc"]},
            "two": "non_compliant",
            "three": {"url": "evidence"},
        }},
        criteria=criteria,
    )

    assert report["service"] == "Example"
    assert report["overall_status"] == "partially_compliant"
    assert report["summary"] == {
        "total": 3, "compliant": 1, "partially_compliant": 0,
        "non_compliant": 1, "not_assessed": 1,
    }
    assert report["criteria"][0]["evidence"] == ["doc"]
    assert report["criteria"][0]["proof_of_compliance"] == "proof"
    assert report["criteria"][2]["evidence"] == {"url": "evidence"}
    assert analyze_module.get_compliance_report(report["analysis_id"]) is report
    assert "does not independently verify" in report["notice"]


@pytest.mark.parametrize("statuses,expected", [
    ([], "not_assessed"),
    (["not_assessed"], "not_assessed"),
    (["compliant", "compliant"], "compliant"),
    (["non_compliant", "not_assessed"], "non_compliant"),
    (["non_compliant", "compliant"], "partially_compliant"),
    (["partially_compliant"], "partially_compliant"),
])
def test_analyze_service_overall_status(statuses, expected):
    from mcp_gaia_x.models.criteria import GaiaXCriterion
    from mcp_gaia_x.tools.analyze_service import analyze_service

    criteria = [GaiaXCriterion(id=str(index), criterion="Criterion") for index in range(len(statuses))]
    data = {"criteria": {str(index): status for index, status in enumerate(statuses)}}
    assert analyze_service(data, criteria=criteria)["overall_status"] == expected


def test_analyze_service_validates_input_and_status():
    from mcp_gaia_x.models.criteria import GaiaXCriterion
    from mcp_gaia_x.tools.analyze_service import analyze_service

    criterion = [GaiaXCriterion(id="one", criterion="First")]
    with pytest.raises(TypeError):
        analyze_service([], criteria=criterion)
    with pytest.raises(TypeError):
        analyze_service({"criteria": []}, criteria=criterion)
    with pytest.raises(ValueError, match="Unsupported status"):
        analyze_service({"one": {"status": "maybe"}}, criteria=criterion)


def test_evaluate_criterion_and_missing_report(monkeypatch):
    from mcp_gaia_x.models.criteria import GaiaXCriterion
    from mcp_gaia_x.tools import analyze_service as analyze_module

    monkeypatch.setattr(analyze_module, "load_cloud_criteria", lambda: [
        GaiaXCriterion(id="one", criterion="First")
    ])
    result = analyze_module.evaluate_criterion("one", {"one": "compliant"})
    assert result["status"] == "compliant"
    with pytest.raises(ValueError, match="Unknown Gaia-X criterion"):
        analyze_module.evaluate_criterion("missing", {})
    with pytest.raises(ValueError, match="No analysis report"):
        analyze_module.get_compliance_report("missing")


def test_validate_gaiax_vc_valid_and_invalid(monkeypatch):
    from mcp_gaia_x.services import did_validator_checker
    from mcp_gaia_x.tools.vc import validate_gaiax_vc

    monkeypatch.setattr(did_validator_checker, "check_did_resolvability", lambda _did: True)
    # Validators import the checker function into the model module.
    from mcp_gaia_x.models import vc as vc_model
    monkeypatch.setattr(vc_model, "check_did_resolvability", lambda _did: True)
    valid_vc = {
        "@context": ["https://www.w3.org/2018/credentials/v1"],
        "type": ["VerifiableCredential"], "id": "did:web:example.com:vc:1",
        "issuer": "did:web:example.com",
        "credentialSubject": {"id": "did:web:example.com", "type": "LegalRegistrationNumber", "gx:vatID": "FR123"},
        "evidence": [{"gx:evidenceOf": "VAT_ID", "gx:evidenceURL": "https://example.com", "gx:executionDate": "2025-01-01T00:00:00Z"}],
        "proof": {"type": "JsonWebSignature2020", "created": "2025-01-01T00:00:00Z", "proofPurpose": "assertionMethod", "verificationMethod": "did:web:example.com#key-1", "jws": "signature"},
    }
    result = validate_gaiax_vc(json.dumps(valid_vc))
    assert result == {"valid": True, "issuer": "did:web:example.com", "subject_type": "LegalRegistrationNumber", "vat_id": "FR123", "evidence_count": 1, "signature_checked": False}

    invalid = validate_gaiax_vc("{}")
    assert invalid["valid"] is False
    assert invalid["errors"]


def test_fetch_gaiax_vc_downloads_and_validates(monkeypatch):
    from mcp_gaia_x.tools import vc

    monkeypatch.setenv("MCP_VC_FETCH_ALLOWED_HOSTS", "example.com")

    class Loop:
        async def getaddrinfo(self, host, port, *, type):
            assert host == "example.com"
            assert port == 443
            return [(None, None, None, None, ("93.184.216.34", port))]

    monkeypatch.setattr(vc.asyncio, "get_running_loop", lambda: Loop())

    class Response:
        status_code = 200
        headers = {}

        def raise_for_status(self):
            pass
        def json(self):
            return {"credential": "payload"}

    class Client:
        def __init__(self, **kwargs):
            assert kwargs["follow_redirects"] is False
        async def __aenter__(self): return self
        async def __aexit__(self, *_args): pass
        async def get(self, url):
            assert url == "https://example.com/vc"
            return Response()

    monkeypatch.setattr(vc.httpx, "AsyncClient", Client)
    monkeypatch.setattr(vc, "validate_gaiax_vc", lambda payload: {"valid": payload == '{"credential": "payload"}'})
    assert asyncio.run(vc.fetch_gaiax_vc("https://example.com/vc")) == {"valid": True}


def test_fetch_gaiax_vc_requires_allowlisted_public_host(monkeypatch):
    from mcp_gaia_x.tools import vc

    monkeypatch.delenv("MCP_VC_FETCH_ALLOWED_HOSTS", raising=False)
    with pytest.raises(ValueError, match="fetching is disabled"):
        asyncio.run(vc.fetch_gaiax_vc("https://example.com/vc"))

    monkeypatch.setenv("MCP_VC_FETCH_ALLOWED_HOSTS", "example.com")

    class Loop:
        async def getaddrinfo(self, *_args, **_kwargs):
            return [(None, None, None, None, ("127.0.0.1", 443))]

    monkeypatch.setattr(vc.asyncio, "get_running_loop", lambda: Loop())

    class Client:
        def __init__(self, **_kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *_args): pass
        async def get(self, _url):
            pytest.fail("private-address hosts must be rejected before the request")

    monkeypatch.setattr(vc.httpx, "AsyncClient", Client)
    with pytest.raises(ValueError, match="public IP addresses"):
        asyncio.run(vc.fetch_gaiax_vc("https://example.com/vc"))
