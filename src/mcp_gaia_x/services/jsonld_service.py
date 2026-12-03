"""JSON-LD parsing helpers."""

import json

from rdflib import Graph


def parse_jsonld(document) -> Graph:
    """Parse an in-memory JSON-LD document into an RDF graph."""
    graph = Graph()
    graph.parse(data=json.dumps(document), format="json-ld")
    return graph
