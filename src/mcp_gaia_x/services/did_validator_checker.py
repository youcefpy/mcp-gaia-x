import re

import requests

from mcp_gaia_x.models.did import DID

DID_REGEX: re.Pattern[str] = re.compile(r"^did:[a-z0-9]+:[A-Za-z0-9._%:\-]+$")
RESOLVER_URL = "https://dev.uniresolver.io/1.0/identifiers/"


def check_did_resolvability(did: str | DID, timeout: int = 10) -> bool:
    did_str = did.value if isinstance(did,DID) else did
    # 1. Syntax check (did:<method>:<method-specific-id>)
    if not isinstance(did_str, str) or not DID_REGEX.match(did_str):
        return False
    # 2. Ask a resolver to resolve it
    try:
        response = requests.get(
            RESOLVER_URL + did_str,
            headers={"Accept": "application/did+ld+json"},
            timeout=timeout,
        )
    except requests.RequestException:
        return False  # network error / timeout

    if response.status_code != 200:
        return False  # 400 invalidDid, 404 notFound, 410 deactivated, etc.

    # 3. Make sure a DID document was actually returned without a resolution error
    try:
        result = response.json()
    except ValueError:
        return False

    doc = result.get("didDocument") or result  # some resolvers return the bare document
    if result.get("didResolutionMetadata", {}).get("error"):
        return False

    return isinstance(doc, dict) and doc.get("id") == did


if __name__ == "__main__":
    print(check_did_resolvability("did:web:example.com"))
    print(check_did_resolvability("did:key:z6MkhaXgBZDvotDkL5257faiztiGiC2QtKLGpbnnEGta2doK"))
    print(check_did_resolvability("not-a-did"))
    print(check_did_resolvability("did:web:raw.githubusercontent.com:youcefpy:did-youcef:main"))