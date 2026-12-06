"""Tests for local services, parsers, and network-backed criteria loaders."""

import json
from io import StringIO

import httpx
import pytest
from rdflib import Graph, Literal, RDF, URIRef

from mcp_gaia_x.core import config
from mcp_gaia_x.models.criteria import GaiaXCriterion
from mcp_gaia_x.parsers.markdown_parser import (
    extract_assessment_criteria,
    extract_criteria,
)
from mcp_gaia_x.services import criteria_loader
from mcp_gaia_x.services import compliance_service
from mcp_gaia_x.services.did_validator_checker import check_did_resolvability
from mcp_gaia_x.services.jsonld_service import parse_jsonld
from mcp_gaia_x.services.report_service import SH, build_report


def test_load_criteria_reads_json_file(monkeypatch):
    expected = {"version": "test", "criteria": [{"id": "one"}]}
    class CriteriaFile:
        def open(self, encoding):
            assert encoding == "utf-8"
            return StringIO(json.dumps(expected))

    path = CriteriaFile()
    monkeypatch.setattr(compliance_service, "COMPLIANCE_PATH", path)

    assert compliance_service.load_criteria() == expected


def test_extract_criteria_parses_markdown_yaml():
    document = """# Criteria

```criteria
id: gx.test
criterion: A test criterion
standard_compliance: ISO 1
permissible_standards:
  - ISO 1
```
"""

    result = extract_criteria(document)

    assert len(result) == 1
    assert result[0].id == "gx.test"
    assert result[0].criterion == "A test criterion"
    assert result[0].permissible_standards == ["ISO 1"]


def test_extract_criteria_ignores_invalid_yaml_block():
    assert extract_criteria("```criteria\nnot: [valid\n```") == []


def test_extract_assessment_criteria_sections_notes_and_subsections():
    document = '''## Assessment of Declaration

Introduction to declarations.

!!!note "Helpful note"
    Provide a signed declaration.

### Required information
Include the provider and service details.

## Assessment of Evidence
Review the evidence source.
'''

    result = extract_assessment_criteria(document)

    assert [item.assessment for item in result] == [
        "Assessment of Declaration", "Assessment of Evidence"
    ]
    assert result[0].description == "Introduction to declarations."
    assert result[0].notes[0].kind == "note"
    assert result[0].notes[0].title == "Helpful note"
    assert result[0].notes[0].content == "Provide a signed declaration."
    assert result[0].subsections[0].title == "Required information"
    assert result[0].subsections[0].description == "Include the provider and service details."
    assert result[1].description == "Review the evidence source."


class _Response:
    def __init__(self, text="", status_code=200):
        self.text = text
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise httpx.HTTPStatusError("bad response", request=None, response=None)


@pytest.fixture(autouse=True)
def clear_criteria_loader_caches():
    loaders = (
        criteria_loader.load_cloud_criteria,
        criteria_loader.load_data_exchenge_criteria,
        criteria_loader.load_digital_services_criteria,
        criteria_loader.load_criteria_participent,
        criteria_loader.load_assessment_method_criterion,
    )
    for loader in loaders:
        loader.cache_clear()
    yield
    for loader in loaders:
        loader.cache_clear()


@pytest.mark.parametrize(
    ("loader_name", "resource", "parser_name", "parsed_value"),
    [
        ("load_cloud_criteria", "criteria_cloud_services.md", "extract_criteria", [GaiaXCriterion(id="one", criterion="Cloud")]),
        ("load_data_exchenge_criteria", "criteria_data_exchange_services.md", "extract_criteria", [GaiaXCriterion(id="one", criterion="Exchange")]),
        ("load_digital_services_criteria", "criteria_digital_services.md", "extract_criteria", [GaiaXCriterion(id="one", criterion="Digital")]),
        ("load_criteria_participent", "criteria_participant.md", "extract_criteria", [GaiaXCriterion(id="one", criterion="Participant")]),
        ("load_assessment_method_criterion", "criteria_assessment_methods.md", "extract_assessment_criteria", ["assessment"]),
    ],
)
def test_criteria_loaders_fetch_and_parse(monkeypatch, loader_name, resource, parser_name, parsed_value):
    requested = []

    def fake_get(url, timeout):
        requested.append((url, timeout))
        return _Response("markdown")

    monkeypatch.setattr(criteria_loader.httpx, "get", fake_get)
    monkeypatch.setattr(criteria_loader, parser_name, lambda _text: parsed_value)

    result = getattr(criteria_loader, loader_name)()

    assert result == parsed_value
    assert requested == [(criteria_loader.url_criterion(resource), 30)]
    # lru_cache should prevent an extra request for the same document.
    assert getattr(criteria_loader, loader_name)() is result
    assert len(requested) == 1


@pytest.mark.parametrize(
    ("loader_name", "parser_name"),
    [
        ("load_cloud_criteria", "extract_criteria"),
        ("load_assessment_method_criterion", "extract_assessment_criteria"),
    ],
)
def test_criteria_loader_rejects_empty_parse(monkeypatch, loader_name, parser_name):
    monkeypatch.setattr(criteria_loader.httpx, "get", lambda *_args, **_kwargs: _Response("markdown"))
    monkeypatch.setattr(criteria_loader, parser_name, lambda _text: [])

    with pytest.raises(ValueError, match="No .* criteria could be parsed"):
        getattr(criteria_loader, loader_name)()


def test_criteria_loader_propagates_http_errors(monkeypatch):
    def fail_get(*_args, **_kwargs):
        request = httpx.Request("GET", "https://example.com")
        response = httpx.Response(503, request=request)
        raise httpx.HTTPStatusError("unavailable", request=request, response=response)

    monkeypatch.setattr(criteria_loader.httpx, "get", fail_get)
    with pytest.raises(httpx.HTTPStatusError):
        criteria_loader.load_cloud_criteria()


def test_check_did_resolvability_rejects_bad_syntax_without_request(monkeypatch):
    def unexpected_request(*_args, **_kwargs):
        raise AssertionError("invalid DID must not trigger a network request")

    monkeypatch.setattr("mcp_gaia_x.services.did_validator_checker.requests.get", unexpected_request)
    assert check_did_resolvability("not-a-did") is False


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        ({"didDocument": {"id": "did:web:example.com"}}, True),
        ({"id": "did:web:example.com"}, True),
        ({"didDocument": {"id": "did:web:other.com"}}, False),
        ({"didDocument": {"id": "did:web:example.com"}, "didResolutionMetadata": {"error": "notFound"}}, False),
    ],
)
def test_check_did_resolvability_checks_response(monkeypatch, response, expected):
    class Response:
        status_code = 200
        def json(self):
            return response

    monkeypatch.setattr("mcp_gaia_x.services.did_validator_checker.requests.get", lambda *_args, **_kwargs: Response())
    assert check_did_resolvability("did:web:example.com") is expected


def test_check_did_resolvability_handles_http_and_json_errors(monkeypatch):
    import requests

    monkeypatch.setattr(
        "mcp_gaia_x.services.did_validator_checker.requests.get",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(requests.Timeout("timeout")),
    )
    assert check_did_resolvability("did:web:example.com") is False

    class BadJsonResponse:
        status_code = 200
        def json(self):
            raise ValueError("bad json")

    monkeypatch.setattr("mcp_gaia_x.services.did_validator_checker.requests.get", lambda *_args, **_kwargs: BadJsonResponse())
    assert check_did_resolvability("did:web:example.com") is False


def test_parse_jsonld_returns_rdf_graph():
    document = {
        "@context": {"name": "https://example.org/name"},
        "@id": "https://example.org/item",
        "name": "sample",
    }

    graph = parse_jsonld(document)

    assert len(graph) == 1
    assert (URIRef("https://example.org/item"), URIRef("https://example.org/name"), Literal("sample")) in graph


@pytest.mark.parametrize(
    "document, message",
    [
        ({"@context": "https://example.org/context.jsonld", "@id": "https://example.org/item"}, "Remote JSON-LD @context"),
        ({"@context": {"@import": "https://example.org/context.jsonld"}, "@id": "https://example.org/item"}, "@import"),
        ({"@context": {"name": {"@id": "https://example.org/name", "@context": "https://example.org/nested.jsonld"}}}, "Remote JSON-LD @context"),
    ],
)
def test_parse_jsonld_rejects_remote_contexts_and_imports(document, message):
    with pytest.raises(ValueError, match=message):
        parse_jsonld(document)


def test_build_report_formats_shacl_validation_results():
    graph = Graph()
    result = URIRef("https://example.org/result")
    graph.add((result, RDF.type, SH.ValidationResult))
    graph.add((result, SH.focusNode, URIRef("https://example.org/service")))
    graph.add((result, SH.resultPath, URIRef("https://example.org/name")))
    graph.add((result, SH.resultMessage, Literal("A name is required.")))
    graph.add((result, SH.sourceShape, URIRef("https://example.org/shape")))

    report = build_report(False, graph, "Validation report")

    assert report == {
        "conforms": False,
        "findings": [{
            "focus_node": "https://example.org/service",
            "path": "https://example.org/name",
            "message": "A name is required.",
            "severity": "Violation",
            "source_shape": "https://example.org/shape",
        }],
        "report": "Validation report",
    }


def test_build_report_defaults_missing_result_details():
    graph = Graph()
    result = URIRef("https://example.org/result")
    graph.add((result, RDF.type, SH.ValidationResult))

    report = build_report(True, graph, "No findings")

    assert report["findings"] == [{
        "focus_node": None, "path": None,
        "message": "Validation constraint was not met.",
        "severity": "Violation", "source_shape": None,
    }]


def test_shacl_service_validates_jsonld_with_shapes():
    from mcp_gaia_x.services.shacl_service import ShaclService

    shapes_path = config.SHAPES_PATH
    service = ShaclService(shapes_path)
    valid_document = json.dumps({
        "@context": {"@vocab": "https://example.org/gaiax/", "dct": "http://purl.org/dc/terms/"},
        "@id": "https://example.org/service/1", "@type": "SelfDescription",
        "dct:title": "Test service",
    })

    assert service.validate_jsonld(valid_document)["valid"] is True

    invalid_document = json.dumps({
        "@context": {"@vocab": "https://example.org/gaiax/"},
        "@id": "https://example.org/service/2", "@type": "SelfDescription",
    })
    invalid_result = service.validate_jsonld(invalid_document)
    assert invalid_result["valid"] is False
    assert "A self-description must include a title" in invalid_result["report"]
