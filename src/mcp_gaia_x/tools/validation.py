"""Self-description validation tool."""

from mcp_gaia_x.core.config import SHAPES_PATH
from mcp_gaia_x.services.jsonld_service import parse_jsonld
from mcp_gaia_x.services.report_service import build_report
from mcp_gaia_x.services.shacl_service import validate_graph


def validate_self_description(document: dict) -> dict:
    graph = parse_jsonld(document)
    conforms, report_graph, report_text = validate_graph(graph, SHAPES_PATH)
    return build_report(conforms, report_graph, report_text)
