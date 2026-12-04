from typing import Any

from openapi_pydantic.compat import ConfigDict
from pydantic import BaseModel, Field, field_validator

from mcp_gaia_x.core.config import VC_CONTEXT_V1, VC_CONTEXT_V2
from mcp_gaia_x.models.did import DID
from mcp_gaia_x.models.vc import GaiaXVerifiableCredential, VCProof


class _VCBase(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")


class GaiaXVerifiablePresentation(_VCBase):
    context: list[str | dict[str, Any]] = Field(alias="@context", min_length=1)
    id: str | None = None
    type: list[str] = Field(min_length=1)
    holder: DID | str | None = None
    # replaces credentialSubject: all credentials to present (e.g. 1 Legal Participant + N Service Offerings)
    verifiable_credential: list[GaiaXVerifiableCredential] = Field(alias="verifiableCredential", min_length=1)
    proof: VCProof | list[VCProof] | None = None   # optional: inner VCs already carry proofs
 
    @field_validator("context")
    @classmethod
    def has_vc_context(cls, v):
        if not any(c in (VC_CONTEXT_V1, VC_CONTEXT_V2) for c in v if isinstance(c, str)):
            raise ValueError("@context must include the W3C VC context")
        return v
 
    @field_validator("type")
    @classmethod
    def must_be_vp(cls, v: list[str]) -> list[str]:
        if "VerifiablePresentation" not in v:
            raise ValueError('type must contain "VerifiablePresentation"')
        return v
 
    # --- helpers (no I/O, no crypto) ---
    def credential_types(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for vc in self.verifiable_credential:
            for t in vc.type:
                out[t] = out.get(t, 0) + 1
        return out
 
    def issuers(self) -> set[str]:
        return {vc.issuer if isinstance(vc.issuer, str) else vc.issuer.value for vc in self.verifiable_credential}
 
    # def subjects(self) -> set[str]:
    #     return set().union(*(vc.subject_ids() for vc in self.verifiable_credential))