from mcp_gaia_x.services.criteria_loader import load_cloud_criteria

criteria = load_cloud_criteria()

# Index pour retrouver rapidement un critère
criteria_by_id = {
    criterion.id: criterion
    for criterion in criteria
}


def get_all_criteria() -> list[dict]:
    return [
        criterion.model_dump()
        for criterion in criteria
    ]



def get_criterion(criterion_id: str) -> dict | None:
    criterion = criteria_by_id.get(criterion_id)

    if criterion is None:
        return None

    return criterion.model_dump()
