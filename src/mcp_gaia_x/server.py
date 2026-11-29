"""FastMCP server registration."""

from fastmcp import FastMCP

from mcp_gaia_x.prompts.audit import AUDIT_PROMPT
from mcp_gaia_x.resources.compliance import compliance_criteria
from mcp_gaia_x.resources.metadata import metadata
from mcp_gaia_x.resources.shapes import shacl_shapes
from mcp_gaia_x.tools.explanation import explain_validation_results
from mcp_gaia_x.tools.validation import validate_self_description

mcp = FastMCP("Gaia-X Compliance Validator")
mcp.resource("gaiax://compliance/criteria")(compliance_criteria)
mcp.resource("gaiax://shapes/active")(shacl_shapes)
mcp.resource("gaiax://metadata")(metadata)
mcp.tool()(validate_self_description)
mcp.tool()(explain_validation_results)
mcp.prompt()(lambda: AUDIT_PROMPT)
