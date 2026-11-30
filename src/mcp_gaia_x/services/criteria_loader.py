from functools import lru_cache

import httpx

from mcp_gaia_x.models.criteria import GaiaXAssessmentMethod, GaiaXCriterion
from mcp_gaia_x.parsers.markdown_parser import (
    extract_assessment_criteria,
    extract_criteria,
)


def url_criterion(resource:str)-> str:
    return (
    "https://gitlab.com/gaia-x/policy-rules-committee/"
    "compliance-document/-/raw/4.0.0/docs/"
    f"{resource}"
    )


@lru_cache(maxsize=1)
def load_cloud_criteria() -> list[GaiaXCriterion]:
    """Fetch and parse the published cloud-service criteria on demand."""
    response = httpx.get(url_criterion("criteria_cloud_services.md"), timeout=30)
    response.raise_for_status()

    criteria = extract_criteria(response.text)
    if not criteria:
        raise ValueError("No cloud-service criteria could be parsed from the published document")
    return criteria

@lru_cache(maxsize=1)
def load_data_exchenge_criteria()-> list[GaiaXCriterion]:
    """Fetch and parse the published data exchange criteria on demand."""
    response = httpx.get(url_criterion("criteria_data_exchange_services.md"), timeout=30)
    response.raise_for_status()

    criteria = extract_criteria(response.text)
    if not criteria:
        raise ValueError("No data-exchange criteria could be parsed from the published document")
    return criteria


@lru_cache(maxsize=1)
def load_digital_services_criteria()-> list[GaiaXCriterion]:
    """Fetch and parse the published criteria digital services on demand."""
    response = httpx.get(url_criterion("criteria_digital_services.md"), timeout=30)
    response.raise_for_status()

    criteria = extract_criteria(response.text)
    if not criteria:
        raise ValueError("No digital-services criteria could be parsed from the published document")
    return criteria


@lru_cache(maxsize=1)
def load_criteria_participent()-> list[GaiaXCriterion]:
    """Fetch and parse the published Gaia-X participant criteria on demand."""
    response = httpx.get(url_criterion("criteria_participant.md"), timeout=30)
    response.raise_for_status()

    criteria = extract_criteria(response.text)
    if not criteria:
        raise ValueError("No participant criteria could be parsed from the published document")
    return criteria


@lru_cache(maxsize=1)
def load_assessment_method_criterion() -> list[GaiaXAssessmentMethod]:
    """Fetch and parse the published cloud-service criteria on demand."""
    response = httpx.get(url_criterion("criteria_assessment_methods.md"), timeout=30)
    response.raise_for_status()

    criteria = extract_assessment_criteria(response.text)
    if not criteria:
        raise ValueError("No cloud-service criteria could be parsed from the published document")
    return criteria
