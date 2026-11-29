"""Validation and report services."""

__all__ = ["ShaclService"]

def __getattr__(name: str):
    """Load service classes on demand, including during ``python -m`` runs."""
    if name == "ShaclService":
        from .shacl_service import ShaclService

        return ShaclService
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
