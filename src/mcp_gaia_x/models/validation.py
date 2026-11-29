"""Validation request and result models."""

from pydantic import BaseModel, Field


class ValidationRequest(BaseModel):
    """JSON-LD document and optional SHACL profile to validate."""

    document: dict = Field(description="JSON-LD self-description to validate")


class ValidationResult(BaseModel):
    """Compact summary of a SHACL validation run."""

    conforms: bool
    report: str
    findings: list[dict] = Field(default_factory=list)
