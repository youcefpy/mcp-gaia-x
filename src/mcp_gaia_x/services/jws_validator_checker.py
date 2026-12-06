import jwt
from jwt.exceptions import InvalidTokenError


def verify_jws(token: str, public_key: str, algorithms: list[str] = ["RS256"]) -> None:
    """Verify a compact JWS signature only; this does not bind it to a VC's contents."""
    try:
        # Note: For Verifiable Credentials (VCs) with detached payloads,
        # you may need options={"verify_signature": True} or jwcrypto
        jwt.decode(token, public_key, algorithms=algorithms)
    except InvalidTokenError as e:
        # Raising ValueError tells Pydantic that validation failed
        raise ValueError(f"Invalid JWS signature: {e}") from e
