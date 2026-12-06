from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator

from ..services.did_validator_checker import check_did_resolvability
from ..services.jws_validator_checker import verify_jws
from .did import DID


class _VCBase(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")


class GaiaXEvidence(_VCBase):
    evidence_of: str = Field(alias="gx:evidenceOf", description="Type de vérification, ex: VAT_ID")
    evidence_url: str = Field(alias="gx:evidenceURL", description="Service utilisé pour vérifier")
    execution_date: datetime = Field(alias="gx:executionDate")


class LegalRegistrationNumber(_VCBase):
    context: str | None = Field(default=None, alias="@context")
    id: DID | str
    type: str
    vat_id: str | None = Field(default=None, alias="gx:vatID")
    vat_country_code: str | None = Field(default=None, alias="gx:vatID-countryCode")

    @field_validator("id")
    @classmethod
    def check_validity_of_did(cls, v: DID | str) -> DID | str:
        did_value = v.value if isinstance(v, DID) else v
        if not check_did_resolvability(did_value):
            raise ValueError(f"invalid DID: {did_value}")
        return v

class VCProof(_VCBase):
    type: str
    created: datetime
    proof_purpose: str = Field(alias="proofPurpose")
    verification_method: DID | str = Field(alias="verificationMethod")
    jws: str

    @field_validator("jws")
    @classmethod
    def check_validity_jws(cls, v: str, info: ValidationInfo) -> str:
        """Check token signature only; verification does not bind it to VC claims."""
        # Structural validators may explicitly opt out of signature checking.
        if info.context and info.context.get("skip_jws_validation"):
            return v

        # Retrieve the public key passed via context
        public_key = info.context.get("public_key") if info.context else None
        if not public_key:
            raise ValueError("Missing 'public_key' in validation context")

        verify_jws(token=v, public_key=public_key)
        return v  # Always return the string 'v', not True!

class GaiaXVerifiableCredential(_VCBase):
    context: list[str] = Field(alias="@context")
    type: list[str]
    id: DID | str
    issuer: DID | str
    # VC 1.1 : issuanceDate / VC 2.0 : validFrom
    issuance_date: datetime | None = Field(default=None, alias="issuanceDate")
    valid_from: datetime | None = Field(default=None, alias="validFrom")
    credential_subject: LegalRegistrationNumber = Field(alias="credentialSubject")
    evidence: list[GaiaXEvidence] = Field(default_factory=list)
    proof: VCProof

    @field_validator("issuer")
    @classmethod
    def check_issuer_did_resolver(cls,v:str)->DID | str:
        did_value = v.value if isinstance(v, DID) else v
        if not check_did_resolvability(did_value):
            raise ValueError(f"invalid DID: {did_value}")
        return v
        
    @field_validator("type")
    @classmethod
    def must_contain_vc_type(cls, v: list[str]) -> list[str]:
        if "VerifiableCredential" not in v:
            raise ValueError('type must contain "VerifiableCredential"')
        return v

    @field_validator("id")
    @classmethod
    def check_validity_of_did(cls, v: DID | str) -> DID | str:
        did_value = v.value if isinstance(v, DID) else v
        if not check_did_resolvability(did_value):
            raise ValueError(f"invalid DID: {did_value}")
        return v


