"""Resources exposing Gaia-X cloud, data-exchange, and assessment criteria."""

from mcp_gaia_x.services.criteria_loader import (
    load_assessment_method_criterion,
    load_cloud_criteria,
    load_criteria_participent,
    load_data_exchenge_criteria,
    load_digital_services_criteria,
)

criteria = load_cloud_criteria()

# Index pour retrouver rapidement un critère
criteria_by_id = {
    criterion.id: criterion
    for criterion in criteria
}


def get_all_criteria_cloud_services() -> list[dict]:
    """Return the complete published criteria list for cloud services."""
    return [
        criterion.model_dump()
        for criterion in criteria
    ]



def get_criterion_cloud_services(criterion_id: str) -> dict | None:
    """Return one cloud-service criterion by its Gaia-X criterion ID."""
    criterion = criteria_by_id.get(criterion_id)

    if criterion is None:
        return None

    return criterion.model_dump()


def get_all_criteria_data_exchange_services() -> list[dict]:
    """Return all published data-exchange service criteria."""
    return [
        criterion.model_dump()
        for criterion in load_data_exchenge_criteria()
    ]


def get_criterion_data_exchange_services(criterion_id: str) -> dict | None:
    """Return one data-exchange criterion by its ID."""
    criterion = next(
        (
            item
            for item in load_data_exchenge_criteria()
            if item.id == criterion_id
        ),
        None,
    )
    return criterion.model_dump() if criterion is not None else None



def get_all_criteria_digital_services() -> list[dict]:
    """Return all published Gaia-X criteria for digital services."""
    return [
        criterion.model_dump()
        for criterion in load_digital_services_criteria()
    ]


def get_criterion_digital_services(criterion_id: str) -> dict | None:
    """Return one digital-service criterion by its Gaia-X criterion ID."""
    criterion = next(
        (
            item
            for item in load_digital_services_criteria()
            if item.id == criterion_id
        ),
        None,
    )
    return criterion.model_dump() if criterion is not None else None


def get_all_criteria_participant() -> list[dict]:
    """Return all published Gaia-X participant criteria."""
    return [
        criterion.model_dump()
        for criterion in load_criteria_participent()
    ]


def get_criterion_participant(criterion_id: str) -> dict | None:
    """Return one participant criterion by its Gaia-X criterion ID."""
    criterion = next(
        (
            item
            for item in load_criteria_participent()
            if item.id == criterion_id
        ),
        None,
    )
    return criterion.model_dump() if criterion is not None else None



assessment_method_criterion = load_assessment_method_criterion()

assessment_criteria_by_assessment = {
    criteria.assessment: criteria for criteria in assessment_method_criterion
}

def get_all_criteria_assessment_method() -> list[dict]:
    """Return the available Gaia-X assessment method descriptions."""
    return [
        criteria.model_dump()
        for criteria in assessment_method_criterion
    ]

def get_criteria_assessment_method(assessment: str) -> dict | None:
    """Return one assessment method by its section title."""
    criteria = assessment_criteria_by_assessment.get(assessment)
    if criteria is None:
        return None
    return criteria.model_dump()
