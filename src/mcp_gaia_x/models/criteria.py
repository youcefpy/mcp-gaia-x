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



####################################
# ASSESSMENT Method
####################################
class GaiaXAdmonition(BaseModel):
    kind: str = Field(description="Admonition type, e.g. note, warning, info (the word after `!!!`)")
    title: str | None = Field(default=None, description='Optional title in quotes after `!!!kind`, e.g. "Permissible standards"')
    content: str = Field(description="Indented body of the admonition, dedented")


class GaiaXSubsection(BaseModel):
    title: str = Field(description="Heading text of a `### ` block")
    description: str = Field(description="Text under the `### ` heading (tables, lists, ...)")


class GaiaXAssessmentMethod(BaseModel):
    assessment: str = Field(description="Title of the section: the text after `## `, e.g. 'Assessment of Declaration'")
    description: str = Field(description="Prose under the `## ` heading, before the first `###` and without admonitions")
    notes: list[GaiaXAdmonition] = Field(default_factory=list, description="`!!!note`, `!!!info`, `!!!warning` blocks inside the section")
    subsections: list[GaiaXSubsection] = Field(default_factory=list, description="`### ` blocks nested under the section")