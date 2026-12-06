"""JSON-LD parsing helpers."""

import json

from rdflib import Graph


def _validate_context(context) -> None:
    if isinstance(context, str):
        raise ValueError("Remote JSON-LD @context URLs are not allowed; provide an inline context")  # noqa: TRY004
    if isinstance(context, list):
        for item in context:
            _validate_context(item)
    elif isinstance(context, dict):
        if "@import" in context:
            raise ValueError("Remote JSON-LD @import is not allowed")
        for definition in context.values():
            if isinstance(definition, dict) and "@context" in definition:
                _validate_context(definition["@context"])


def _check_local_contexts(document) -> None:
    """Reject remote JSON-LD contexts and imports before RDFLib parses input."""
    if isinstance(document, dict):
        for key, value in document.items():
            if key == "@context":
                _validate_context(value)
            elif isinstance(value, (dict, list)):
                _check_local_contexts(value)
    elif isinstance(document, list):
        for item in document:
            _check_local_contexts(item)


def parse_jsonld(document) -> Graph:
    """Parse JSON-LD with inline contexts only, preventing remote context fetches."""
    _check_local_contexts(document)
    graph = Graph()
    graph.parse(data=json.dumps(document), format="json-ld")
    return graph
