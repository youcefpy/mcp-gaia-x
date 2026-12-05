import json

import httpx
from pydantic import ValidationError

from mcp_gaia_x.models.vc import GaiaXVerifiableCredential


def validate_gaiax_vc(vc_json: str) -> dict:
    """Validate the STRUCTURE of a Gaia-X Verifiable Credential.

    This does not verify the signature or the actual content (VAT, etc.).

    Args:
        vc_json: The complete VC as a JSON string.
    """
    try:
        vc = GaiaXVerifiableCredential.model_validate_json(
            vc_json,
            context={"skip_jws_validation": True},
        )
    except ValidationError as e:
        return {
            "valid": False,
            "errors": [{"field": ".".join(map(str, err["loc"])), "message": err["msg"]} for err in e.errors()],
        }
    return {
        "valid": True,
        "issuer": vc.issuer,
        "subject_type": vc.credential_subject.type,
        "vat_id": vc.credential_subject.vat_id,
        "evidence_count": len(vc.evidence),
        "signature_checked": False,  # on dit clairement ce qui n'est PAS vérifié
    }



async def fetch_gaiax_vc(url: str) -> dict:
    """Download a VC from a resolvable URI, then validate its structure."""
    async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
        r = await client.get(url)
        r.raise_for_status()
    return validate_gaiax_vc(json.dumps(r.json()))
