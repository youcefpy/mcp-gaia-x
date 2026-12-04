"""Paths and version settings for local Gaia-X resources."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data" / "gaiax"
COMPLIANCE_VERSION = "4.0.0"
SHAPES_VERSION = "2.5.0"
COMPLIANCE_PATH = DATA_DIR / "compliance" / COMPLIANCE_VERSION / "criteria.json"
SHAPES_PATH = DATA_DIR / "shapes" / "ontology" / SHAPES_VERSION / "shapes.ttl"

VC_CONTEXT_V1 = "https://www.w3.org/2018/credentials/v1"
VC_CONTEXT_V2 = "https://www.w3.org/ns/credentials/v2"
