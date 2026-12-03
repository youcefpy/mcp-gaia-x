"""Analyze supplied service evidence against Gaia-X criteria."""

from uuid import uuid4

from mcp_gaia_x.models.criteria import GaiaXCriterion
from mcp_gaia_x.services.criteria_loader import load_cloud_criteria

_REPORTS: dict[str, dict] = {}
_ALLOWED_STATUSES = {
    "compliant",
    "partially_compliant",
    "non_compliant",
    "not_assessed",
}


def analyze_service(service_data: dict, criteria: list[dict] | None = None) -> dict:
    """
    Compare supplied criterion assessments/evidence with Gaia-X criteria.

    ``service_data["criteria"]`` may map criterion IDs to an explicit status
    string or to an object containing ``status`` and/or ``evidence``. Evidence
    alone is reported as provided; the tool does not decide whether it proves
    compliance.
    """
    if not isinstance(service_data, dict):
        raise TypeError("service_data must be an object")

    loaded = criteria if criteria is not None else load_cloud_criteria()
    criterion_list = [
        item if isinstance(item, GaiaXCriterion) else GaiaXCriterion.model_validate(item)
        for item in loaded
    ]
    assessments = service_data.get("criteria", service_data)
    if not isinstance(assessments, dict):
        raise TypeError('service_data["criteria"] must map criterion IDs to assessments')

    results = [_assess_criterion(item, assessments) for item in criterion_list]
    statuses = [item["status"] for item in results]
    counts = {status: statuses.count(status) for status in sorted(_ALLOWED_STATUSES)}
    overall_status = _overall_status(statuses)
    analysis_id = str(uuid4())
    report = {
        "analysis_id": analysis_id,
        "service": service_data.get("name") or service_data.get("service_name"),
        "overall_status": overall_status,
        "summary": {"total": len(results), **counts},
        "criteria": results,
        "notice": (
            "This report organizes supplied assessments and evidence. "
            "It does not independently verify evidence or make a legal determination."
        ),
    }
    _REPORTS[analysis_id] = report
    return report


def evaluate_criterion(
    criterion_id: str,
    service_data: dict,
) -> dict:
    """Evaluate one criterion ID using the supplied service assessment."""
    criterion = next(
        (item for item in load_cloud_criteria() if item.id == criterion_id),
        None,
    )
    if criterion is None:
        raise ValueError(f"Unknown Gaia-X criterion ID {criterion_id!r}")

    assessments = service_data.get("criteria", service_data)
    if not isinstance(assessments, dict):
        raise TypeError('service_data["criteria"] must map criterion IDs to assessments')
    return _assess_criterion(criterion, assessments)


def _assess_criterion(criterion: GaiaXCriterion, assessments: dict) -> dict:
    """Return the supplied assessment for one criterion without guessing."""

    supplied = assessments.get(criterion.id)
    if isinstance(supplied, str) and supplied.lower() in _ALLOWED_STATUSES:
        status = supplied.lower()
        evidence = None
    elif isinstance(supplied, dict):
        raw_status = supplied.get("status", "not_assessed")
        status = str(raw_status).lower()
        if status not in _ALLOWED_STATUSES:
            raise ValueError(
                f"Unsupported status {raw_status!r} for criterion {criterion.id}; "
                f"choose from {', '.join(sorted(_ALLOWED_STATUSES))}"
            )
        evidence = supplied.get("evidence")
        if "evidence" not in supplied:
            evidence = {key: value for key, value in supplied.items() if key != "status"}
    elif supplied is None:
        status = "not_assessed"
        evidence = None
    else:
        # A plain value is evidence content, not proof that a criterion passes.
        status = "not_assessed"
        evidence = supplied

    return {
        "id": criterion.id,
        "criterion": criterion.criterion,
        "status": status,
        "evidence": evidence,
        "proof_of_compliance": criterion.proof_of_compliance,
        "declaration": criterion.declaration,
        "standard_compliance": criterion.standard_compliance,
    }


def _overall_status(statuses: list[str]) -> str:
    if not statuses or all(status == "not_assessed" for status in statuses):
        return "not_assessed"
    if all(status == "compliant" for status in statuses):
        return "compliant"
    if "non_compliant" in statuses and all(
        status in {"non_compliant", "not_assessed"} for status in statuses
    ):
        return "non_compliant"
    return "partially_compliant"

def get_compliance_report(analysis_id: str) -> dict:
    """Retrieve a report created earlier in this server process."""
    report = _REPORTS.get(analysis_id)
    if report is None:
        raise ValueError(f"No analysis report found for ID {analysis_id!r}")
    return report
