"""Self-description validation tool."""
from pathlib import Path

from pyshacl import validate
from rdflib import Graph

from mcp_gaia_x.core.config import SHAPES_PATH
from mcp_gaia_x.services.jsonld_service import parse_jsonld
from mcp_gaia_x.services.report_service import build_report


def validate_graph(graph: Graph, path: Path) -> tuple[bool, Graph, str]:
    """Validate an RDF data graph against SHACL shapes in a Turtle file.

    Returns the conformance result, the SHACL report graph, and its text form.
    """
    shapes_path = Path(path)
    if not shapes_path.is_file():
        raise FileNotFoundError(f"SHACL shapes file not found: {shapes_path}")

    shapes_graph = Graph()
    shapes_graph.parse(shapes_path, format="turtle")

    conforms, report_graph, report_text = validate(
        data_graph=graph,
        shacl_graph=shapes_graph,
        inference="none",
        abort_on_first=False,
    )
    return bool(conforms), report_graph, str(report_text)

def validate_self_description(document: dict) -> dict:
    graph = parse_jsonld(document)
    conforms, report_graph, report_text = validate_graph(graph, SHAPES_PATH)
    return build_report(conforms, report_graph, report_text)
