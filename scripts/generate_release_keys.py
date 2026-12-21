from __future__ import annotations
import base64
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
root=Path(__file__).resolve().parents[1];key=Ed25519PrivateKey.generate()
private=key.private_bytes(serialization.Encoding.Raw,serialization.PrivateFormat.Raw,serialization.NoEncryption())
public=key.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
secret=Path.home()/".nombra"/"secrets"/"release-signing-key.b64";secret.parent.mkdir(parents=True,exist_ok=True);secret.write_text(base64.b64encode(private).decode())
try:secret.chmod(0o600)
except OSError:pass
(root/"installer"/"trusted_release_key.py").write_text('PUBLIC_KEY_B64 = "'+base64.b64encode(public).decode()+'"\n')
print("Private signing key saved outside repository:",secret)
print("Set GitHub Actions secret NOMBRA_RELEASE_SIGNING_KEY_B64 to its contents.")
