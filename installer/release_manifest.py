from __future__ import annotations
import base64,json,re
from installer.network_security import validate_release_url
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

REQUIRED_PLATFORMS=("windows-x64","linux-x64","macos-arm64","macos-x64")

def verify_manifest(raw,signature,public_b64):
    try:
        key=Ed25519PublicKey.from_public_bytes(base64.b64decode(public_b64,validate=True))
        key.verify(base64.b64decode(signature,validate=True),raw)
        data=json.loads(raw)
    except Exception as e:
        raise ValueError("Release manifest signature or format is invalid") from e
    if data.get("product")!="NomBra Infinity" or data.get("schema_version")!=1:
        raise ValueError("Unexpected release manifest")
    if data.get("channel")!="stable":
        raise ValueError("Installer only accepts stable releases")
    platforms=data.get("platforms")
    if not isinstance(platforms,dict):
        raise ValueError("Release manifest has no platform map")
    for name in REQUIRED_PLATFORMS:
        item=platforms.get(name)
        if not isinstance(item,dict):
            raise ValueError("Release is missing platform "+name)
        for field in ("asset","setup_asset"):
            value=item.get(field)
            if not isinstance(value,str) or not value or value in (".","..") or "/" in value or "\\" in value:
                raise ValueError("Invalid asset filename in manifest")
        for field in ("sha256","setup_sha256"):
            if not isinstance(item.get(field),str) or re.fullmatch(r"[0-9a-f]{64}",item[field]) is None:
                raise ValueError("Invalid SHA-256 in manifest")
        for field in ("size","setup_size"):
            if not isinstance(item.get(field),int) or item[field]<=0:
                raise ValueError("Invalid asset size in manifest")
        validate_release_url(item.get("url",""))
    return data
