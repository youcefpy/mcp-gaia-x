import json
import os
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from mcp_gaia_x.core.config import VC_CONTEXT_V1
from mcp_gaia_x.models.vp import GaiaXVerifiablePresentation


def _resolve_vp_file(path: str) -> Path:
    """Resolve a VP file under the operator-controlled VP file directory."""
    configured_root = os.environ.get("MCP_VP_FILES_DIR", "vp_files")
    root = Path(configured_root).expanduser().resolve()
    candidate = Path(path).expanduser()
    if not candidate.is_absolute():
        candidate = root / candidate
    resolved = candidate.resolve()
    try:
        resolved.relative_to(root)
    except ValueError as error:
        raise ValueError(f"VP files must be inside the configured directory: {root}") from error
    return resolved


def _load(obj: dict[Any,Any] | list[dict[Any,Any]] | None, path: str | None, what: str) -> Any:
    """Accept inline JSON or a path inside the configured VP file directory."""
    
    if obj is not None and path is not None:
        raise ValueError(f"provide only one of {what} or {what}_path")
    if obj is not None:
        return obj
    if path is None:
        raise ValueError(f"provide {what} or {what}_path")
    return json.loads(_resolve_vp_file(path).read_text(encoding="utf-8"))
 
def _errors(e: ValidationError) -> list[dict]:
    return [{"loc": ".".join(map(str, x["loc"])), "msg": x["msg"]} for x in e.errors()]
 
 
def _summary(vp: GaiaXVerifiablePresentation) -> dict:
    return {
        "holder": vp.holder,
        "credential_count": len(vp.verifiable_credential),
        "credential_types": vp.credential_types(),
        "issuers": sorted(vp.issuers()),
        "has_vp_proof": vp.proof is not None,
    }

def vp_create(
    holder: str,
    credentials: list[dict] | None = None,
    path: str | None = None,
    id: str | None = None,
    output_path: str | None = None,
) -> dict:
    """Bundle Verifiable Credentials into an UNSIGNED Gaia-X Verifiable Presentation.
 
    Give the credentials inline, or as credentials_path to a JSON file holding a list.
    If output_path is set, the VP is written there and only a summary is returned.
    """
    creds = _load(credentials, path, "credentials")
    vp = {
        "@context": [VC_CONTEXT_V1],
        "type": ["VerifiablePresentation"],
        "holder": holder,
        "verifiableCredential": creds,
    }
    if id:
        vp["id"] = id
    try:
        model = GaiaXVerifiablePresentation.model_validate(
            vp,
            context={"skip_jws_validation": True},
        )
    except ValidationError as e:
        return {"ok": False, "errors": _errors(e)}
    dumped = model.model_dump(by_alias=True, exclude_none=True, mode="json")
    if output_path:
        target = _resolve_vp_file(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(dumped, indent=2), encoding="utf-8")
        return {"ok": True, "written_to": output_path, "summary": _summary(model)}
    return {"ok": True, "vp": dumped, "summary": _summary(model)}
 
 
def vp_validate(vp: dict | None = None, vp_path: str | None = None) -> dict:
    """Validate VP structure without JWS verification; DID checks may contact a resolver."""
    try:
        model = GaiaXVerifiablePresentation.model_validate(
            _load(vp, vp_path, "vp"),
            context={"skip_jws_validation": True},
        )
    except ValidationError as e:
        return {"valid": False, "errors": _errors(e)}
    return {"valid": True, "summary": _summary(model)}
 

def vp_inspect(vp: dict | None = None, vp_path: str | None = None) -> dict:
    """Summarize a VP: holder, credential counts per type, issuers (read-only)."""
    model = GaiaXVerifiablePresentation.model_validate(
        _load(vp, vp_path, "vp"),
        context={"skip_jws_validation": True},
    )
    return _summary(model)
