"""FastMCP server registration."""
from fastmcp import FastMCP

from mcp_gaia_x.prompts.audit import AUDIT_PROMPT
from mcp_gaia_x.resources.compliance import compliance_criteria
from mcp_gaia_x.resources.criteria import (
    get_all_criteria_assessment_method,
    get_all_criteria_cloud_services,
    get_criteria_assessment_method,
    get_criterion_cloud_services,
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

mcp = FastMCP("Gaia-X Compliance Validator")

# resource criteria
mcp.resource(uri="gaiax://criteria/cloud-services")(get_all_criteria_cloud_services)
mcp.resource(uri="gaiax://criteria/cloud-services/{criterion_id}")(get_criterion_cloud_services)
mcp.resource(uri="gaiax://criteria/assessment-method")(get_all_criteria_assessment_method)
mcp.resource(uri="gaiax://criteria/assessment-method/{assessment}")(get_criteria_assessment_method)
# resource compliance
mcp.resource(uri="gaiax://compliance/criteria")(compliance_criteria)
mcp.resource(uri="gaiax://shapes/active")(shacl_shapes)
mcp.resource(uri="gaiax://metadata")(metadata)


# tools criterion
mcp.tool()(analyze_service)
mcp.tool()(evaluate_criterion)
mcp.tool()(get_compliance_report)

#tools
mcp.tool()(validate_self_description)
mcp.tool()(explain_validation_results)
mcp.tool()(analyze_service)

# prompt
mcp.prompt()(lambda: AUDIT_PROMPT)
