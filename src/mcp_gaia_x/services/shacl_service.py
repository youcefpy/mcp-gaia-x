from pathlib import Path

from pyshacl import validate
from rdflib import Graph

from mcp_gaia_x.core.config import PROJECT_ROOT, SHAPES_PATH


class ShaclService:

    def __init__(self, shapes_path: Path):
        self.shapes_path = shapes_path

    def validate_jsonld(self, jsonld: str) -> dict:

        # Parse JSON-LD
        data_graph = Graph()
        data_graph.parse(
            data=jsonld,
            format="json-ld"
        )

        # Load SHACL shapes
        shapes_graph = Graph()
        shapes_graph.parse(
            self.shapes_path,
            format="turtle"
        )

        # Execute validation
        conforms, _ , results_text = validate(
            data_graph=data_graph,
            shacl_graph=shapes_graph,
            inference="none",
            abort_on_first=False
        )

        return {
            "valid": bool(conforms),
            "report": results_text
        }


if __name__ == "__main__":
    """Run a quick check against the bundled valid and invalid examples."""
    service = ShaclService(SHAPES_PATH)
    
    valid_example = (PROJECT_ROOT / "examples" / "valid.jsonld").read_text(
        encoding="utf-8"
    )
    print(valid_example)
    invalid_example = (PROJECT_ROOT / "examples" / "invalid.jsonld").read_text(
        encoding="utf-8"
    )
    print(invalid_example)

    valid_result = service.validate_jsonld(valid_example)
    print(valid_result)
    invalid_result = service.validate_jsonld(invalid_example)
    print(invalid_result)
    assert valid_result["valid"], valid_result["report"]
    assert not invalid_result["valid"], invalid_result["report"]
