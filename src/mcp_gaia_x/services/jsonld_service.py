"""JSON-LD parsing helpers."""

from typing import Any

from rdflib import Graph


def parse_jsonld(document: dict[str, Any]) -> Graph:
    """Parse an in-memory JSON-LD document into an RDF graph."""
    graph = Graph()
    graph.parse(data=document, format="json-ld")
    return graph
