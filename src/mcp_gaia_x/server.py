"""FastMCP server registration."""
from fastmcp import FastMCP

from mcp_gaia_x.prompts.audit import AUDIT_PROMPT
from mcp_gaia_x.resources.compliance import compliance_criteria
from mcp_gaia_x.resources.criteria import (
    get_all_criteria_assessment_method,
    get_all_criteria_cloud_services,
    get_all_criteria_data_exchange_services,
    get_all_criteria_digital_services,
    get_all_criteria_participant,
    get_criteria_assessment_method,
    get_criterion_cloud_services,
    get_criterion_data_exchange_services,
    get_criterion_digital_services,
    get_criterion_participant,
)
from mcp_gaia_x.resources.metadata import metadata
from mcp_gaia_x.resources.shapes import shacl_shapes
from mcp_gaia_x.tools.analyze_service import (
    analyze_service,
    evaluate_criterion,
    get_compliance_report,
)
from mcp_gaia_x.tools.explanation import explain_validation_results
from mcp_gaia_x.tools.validation import validate_self_description
from mcp_gaia_x.tools.vc import fetch_gaiax_vc, validate_gaiax_vc
from mcp_gaia_x.tools.vp import vp_create, vp_inspect, vp_validate

mcp = FastMCP("Gaia-X Compliance Validator")

# Criteria resources
mcp.resource(
    uri="gaiax://criteria/cloud-services",
    name="Cloud service criteria",
    description="List all published Gaia-X criteria for cloud services.",
)(get_all_criteria_cloud_services)
mcp.resource(
    uri="gaiax://criteria/cloud-services/{criterion_id}",
    name="Cloud service criterion",
    description="Get one cloud-service criterion by its Gaia-X criterion ID.",
)(get_criterion_cloud_services)
mcp.resource(
    uri="gaiax://criteria/data-exchange-services",
    name="Data exchange criteria",
    description="List all published Gaia-X criteria for data-exchange services.",
)(get_all_criteria_data_exchange_services)
mcp.resource(
    uri="gaiax://criteria/data-exchange-services/{criterion_id}",
    name="Data exchange criterion",
    description="Get one data-exchange criterion by its Gaia-X criterion ID.",
)(get_criterion_data_exchange_services)
mcp.resource(
    uri="gaiax://criteria/digital-services",
    name="Digital services criteria",
    description="List all published Gaia-X criteria for digital services.",
)(get_all_criteria_digital_services)
mcp.resource(
    uri="gaiax://criteria/digital-services/{criterion_id}",
    name="Digital service criterion",
    description="Get one digital-service criterion by its Gaia-X criterion ID.",
)(get_criterion_digital_services)
mcp.resource(
    uri="gaiax://criteria/participants",
    name="Participant criteria",
    description="List all published Gaia-X criteria for participants.",
)(get_all_criteria_participant)
mcp.resource(
    uri="gaiax://criteria/participants/{criterion_id}",
    name="Participant criterion",
    description="Get one participant criterion by its Gaia-X criterion ID.",
)(get_criterion_participant)
mcp.resource(
    uri="gaiax://criteria/assessment-method",
    name="Assessment methods",
    description="List the published Gaia-X assessment method descriptions.",
)(get_all_criteria_assessment_method)
mcp.resource(
    uri="gaiax://criteria/assessment-method/{assessment}",
    name="Assessment method",
    description="Get an assessment method by its section title.",
)(get_criteria_assessment_method)

# Compliance resources
mcp.resource(
    uri="gaiax://compliance/criteria",
    name="Compliance criteria document",
    description="Return the bundled versioned compliance criteria document as JSON.",
)(compliance_criteria)
mcp.resource(
    uri="gaiax://shapes/active",
    name="Active SHACL shapes",
    description="Return the active SHACL validation shapes in Turtle format.",
)(shacl_shapes)
mcp.resource(
    uri="gaiax://metadata",
    name="Server metadata",
    description="Return server metadata and the active criteria and shapes versions.",
)(metadata)


# tools criterion
mcp.tool(
    description=(
        "Compare supplied service assessments and evidence with the published Gaia-X "
        "cloud criteria. Returns per-criterion statuses and an overall summary; it "
        "does not verify evidence or make a legal determination."
    )
)(analyze_service)
mcp.tool(
    description=(
        "Return the supplied status and evidence for one Gaia-X cloud criterion. "
        "This tool does not independently verify the evidence."
    )
)(evaluate_criterion)
mcp.tool(
    description="Retrieve a compliance analysis report by its analysis ID from this server process."
)(get_compliance_report)

#tools
mcp.tool(
    description=(
        "Validate an in-memory JSON-LD self-description against the active SHACL "
        "shapes and return its conformance result and findings."
    )
)(validate_self_description)
mcp.tool(
    description="Summarize the conformance result and findings returned by self-description validation."
)(explain_validation_results)
mcp.tool(
    description=(
        "Check whether a Gaia-X Verifiable Credential has the expected structure. "
        "This does not verify its proof signature or the truth of its claims."
    )
)(validate_gaiax_vc)
mcp.tool(
    description=(
        "Fetch a Verifiable Credential from an HTTPS host configured in "
        "MCP_VC_FETCH_ALLOWED_HOSTS and check its Gaia-X credential structure. "
        "Redirects are restricted to the same allowlist. This does not verify its "
        "proof signature or the truth of its claims."
    )
)(fetch_gaiax_vc)


mcp.tool(
    description=(
        "Create an unsigned Gaia-X Verifiable Presentation from inline credentials "
        "or a JSON file inside MCP_VP_FILES_DIR (./vp_files by default). Optionally "
        "write the presentation to a file in that same directory; otherwise "
        "return it with a summary. This does not create or verify a presentation proof."
    )
)(vp_create)

mcp.tool(
    description=(
        "Check the structure of an in-memory Gaia-X Verifiable Presentation or one "
        "loaded from MCP_VP_FILES_DIR (./vp_files by default), and return validation "
        "errors or a summary. "
        "This skips JWS signature verification; DID resolvability checks may contact "
        "an external resolver."
    )
)(vp_validate)

mcp.tool(
    description=(
        "Summarize a Gaia-X Verifiable Presentation supplied in memory or from a "
        "JSON file inside MCP_VP_FILES_DIR (./vp_files by default), including its "
        "holder, credential count, credential types, "
        "issuers, and whether it has a presentation proof."
    )
)(vp_inspect)

# prompt
def lambda_handler():
    return AUDIT_PROMPT

mcp.prompt(
    description=(
        "Review a Gaia-X validation report, explain its findings using only the "
        "report data, and suggest evidence to check next. Keep SHACL results "
        "separate from legal or certification conclusions."
    )
)(lambda_handler)
