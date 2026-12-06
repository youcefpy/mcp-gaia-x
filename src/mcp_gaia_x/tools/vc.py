import asyncio
import ipaddress
import json
import os
import socket
from urllib.parse import urljoin, urlsplit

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
    """Fetch a VC from an HTTPS host in MCP_VC_FETCH_ALLOWED_HOSTS, then check structure."""
    allowed_hosts = {
        host.strip().lower().rstrip(".")
        for host in os.environ.get("MCP_VC_FETCH_ALLOWED_HOSTS", "").split(",")
        if host.strip()
    }
    if not allowed_hosts:
        raise ValueError("VC fetching is disabled; configure MCP_VC_FETCH_ALLOWED_HOSTS")

    async def check_url(candidate: str) -> None:
        parts = urlsplit(candidate)
        hostname = (parts.hostname or "").lower().rstrip(".")
        if (
            parts.scheme != "https"
            or not hostname
            or parts.username is not None
            or parts.password is not None
            or (parts.port is not None and parts.port != 443)
            or hostname not in allowed_hosts
        ):
            raise ValueError("VC URL must use HTTPS and an explicitly allowed host")
        try:
            addresses = await asyncio.get_running_loop().getaddrinfo(
                hostname,
                parts.port or 443,
                type=socket.SOCK_STREAM,
            )
        except socket.gaierror as error:
            raise ValueError("VC host could not be resolved") from error
        if not addresses or any(
            not ipaddress.ip_address(address[4][0]).is_global
            for address in addresses
        ):
            raise ValueError("VC host must resolve only to public IP addresses")

    current_url = url
    async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
        for redirect_count in range(4):
            await check_url(current_url)
            response = await client.get(current_url)
            status_code = getattr(response, "status_code", 200)
            if status_code in (301, 302, 303, 307, 308):
                location = response.headers.get("location")
                if not location or redirect_count == 3:
                    raise ValueError("VC URL redirected too many times or without a location")
                current_url = urljoin(current_url, location)
                continue
            response.raise_for_status()
            r = response
            break
        else:
            raise ValueError("VC URL redirected too many times")
    return validate_gaiax_vc(json.dumps(r.json()))
