import httpx

from mcp_gaia_x.models.criteria import GaiaXCriterion
from mcp_gaia_x.parsers.markdown_parser import extract_criteria

URL = (
    "https://gitlab.com/gaia-x/policy-rules-committee/"
    "compliance-document/-/raw/4.0.0/docs/"
    "criteria_cloud_services.md"
)


def load_cloud_criteria() -> list[GaiaXCriterion]:

    response = httpx.get(URL, timeout=30)
    response.raise_for_status()

    return extract_criteria(response.text)


criteria = load_cloud_criteria()
print(f"Total criteria: {len(criteria)}")

for criterion in criteria[:3]:
    print(criterion.id)
    print(criterion.criterion)
    print(criterion.permissible_standards)
    print("-------------------")