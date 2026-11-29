"""Build a stable report object from SHACL validation output."""

from rdflib import Graph, Namespace, RDF

SH = Namespace("http://www.w3.org/ns/shacl#")


def build_report(conforms: bool, report_graph: Graph, report_text: str) -> dict:
    findings = []
    for result in report_graph.subjects(RDF.type, SH.ValidationResult):
        def value(predicate):
            item = report_graph.value(result, predicate)
            return str(item) if item is not None else None

        findings.append({
            "focus_node": value(SH.focusNode),
            "path": value(SH.resultPath),
            "message": value(SH.resultMessage) or "Validation constraint was not met.",
            "severity": value(SH.resultSeverity) or "Violation",
            "source_shape": value(SH.sourceShape),
        })
    return {"conforms": conforms, "findings": findings, "report": report_text}
