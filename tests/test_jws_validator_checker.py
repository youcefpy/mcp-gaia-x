import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

from mcp_gaia_x.models.vc import VCProof
from mcp_gaia_x.services.jws_validator_checker import verify_jws


def test_verify_jws_and_vc_proof_validator_accept_valid_signature():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("ascii")
    token = jwt.encode({"sub": "did:web:example.com"}, private_pem, algorithm="RS256")

    assert verify_jws(token, public_pem) is None
    proof = VCProof.model_validate(
        {
            "type": "JsonWebSignature2020",
            "created": "2025-01-01T00:00:00Z",
            "proofPurpose": "assertionMethod",
            "verificationMethod": "did:web:example.com#key-1",
            "jws": token,
        },
        context={"public_key": public_pem},
    )
    assert proof.jws == token


def test_vc_proof_validator_rejects_invalid_signature():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("ascii")

    with pytest.raises(ValueError, match="Invalid JWS signature"):
        VCProof.model_validate(
            {
                "type": "JsonWebSignature2020",
                "created": "2025-01-01T00:00:00Z",
                "proofPurpose": "assertionMethod",
                "verificationMethod": "did:web:example.com#key-1",
                "jws": "not.a.valid.signature",
            },
            context={"public_key": public_pem},
        )
