"""Finding model for human-readable validation issues."""

from pydantic import BaseModel


class Finding(BaseModel):
    focus_node: str | None = None
    path: str | None = None
    message: str
    severity: str = "Violation"
    source_shape: str | None = None
