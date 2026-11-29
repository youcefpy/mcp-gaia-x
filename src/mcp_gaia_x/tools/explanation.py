"""Turn validation findings into a concise explanation."""


def explain_validation_results(result: dict) -> dict:
    findings = result.get("findings", [])
    if result.get("conforms"):
        summary = "The JSON-LD document conforms to the active SHACL shapes."
    else:
        summary = f"Found {len(findings)} validation finding(s). Review each message and path."
    return {"summary": summary, "findings": findings}
