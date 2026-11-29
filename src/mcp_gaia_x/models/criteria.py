from pydantic import BaseModel, ConfigDict, Field


class GaiaXCriterion(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    criterion: str

    standard_compliance: str | None = None

    labelL1: str | None = None
    labelL2: str | None = None
    labelL3: str | None = None

    proof_of_compliance: str | None = None
    declaration: str | None = None

    permissible_standards: list[str] = Field(default_factory=list)
    example_standards: list[str] = Field(default_factory=list)