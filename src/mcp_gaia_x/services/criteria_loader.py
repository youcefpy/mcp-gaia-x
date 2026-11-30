from functools import lru_cache

import httpx

from mcp_gaia_x.models.criteria import GaiaXAssessmentMethod, GaiaXCriterion
from mcp_gaia_x.parsers.markdown_parser import (
    extract_assessment_criteria,
    extract_criteria,
)

URL_CLOUD_SERVICES = (
    "https://gitlab.com/gaia-x/policy-rules-committee/"
    "compliance-document/-/raw/4.0.0/docs/"
    "criteria_cloud_services.md"
)


@lru_cache(maxsize=1)
def load_cloud_criteria() -> list[GaiaXCriterion]:
    """Fetch and parse the published cloud-service criteria on demand."""
    response = httpx.get(URL_CLOUD_SERVICES, timeout=30)
    response.raise_for_status()

    criteria = extract_criteria(response.text)
    if not criteria:
        raise ValueError("No cloud-service criteria could be parsed from the published document")
    return criteria




URL_ASSESSMENT_METHOD = "https://gitlab.com/gaia-x/policy-rules-committee/compliance-document/-/raw/4.0.0/docs/criteria_assessment_methods.md"

@lru_cache(maxsize=1)
def load_assessment_method_criterion() -> list[GaiaXAssessmentMethod]:
    """Fetch and parse the published cloud-service criteria on demand."""
    response = httpx.get(URL_ASSESSMENT_METHOD, timeout=30)
    response.raise_for_status()

    criteria = extract_assessment_criteria(response.text)
    if not criteria:
        raise ValueError("No cloud-service criteria could be parsed from the published document")
    return criteria
