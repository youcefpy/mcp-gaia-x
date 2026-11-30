from mcp_gaia_x.services.criteria_loader import (
    load_assessment_method_criterion,
    load_cloud_criteria,
)

criteria = load_cloud_criteria()

# Index pour retrouver rapidement un critère
criteria_by_id = {
    criterion.id: criterion
    for criterion in criteria
}


def get_all_criteria_cloud_services() -> list[dict]:
    return [
        criterion.model_dump()
        for criterion in criteria
    ]



def get_criterion_cloud_services(criterion_id: str) -> dict | None:
    criterion = criteria_by_id.get(criterion_id)

    if criterion is None:
        return None

    return criterion.model_dump()




assessment_method_criterion = load_assessment_method_criterion()

assessment_criteria_by_assessment = {
    criteria.assessment: criteria for criteria in assessment_method_criterion
}

def get_all_criteria_assessment_method() -> list[dict]:
    return [
        criteria.model_dump()
        for criteria in assessment_method_criterion
    ]

def get_criteria_assessment_method(assessment: str) -> dict | None:
    criteria = assessment_criteria_by_assessment.get(assessment)
    if criteria is None:
        return None
    return criteria.model_dump()