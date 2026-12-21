from __future__ import annotations
import base64,json
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
def verify_manifest(raw,signature,public_b64):
    try:
        key=Ed25519PublicKey.from_public_bytes(base64.b64decode(public_b64,validate=True))
        key.verify(base64.b64decode(signature,validate=True),raw)
        data=json.loads(raw)
    except Exception as e:raise ValueError("Release manifest signature or format is invalid") from e
    if data.get("product")!="NomBra Infinity" or data.get("schema_version")!=1:raise ValueError("Unexpected release manifest")
    return data
