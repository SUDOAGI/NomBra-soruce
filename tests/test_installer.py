import base64,json,unittest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from installer.network_security import validate_release_url
from installer.release_manifest import verify_manifest

class InstallerTests(unittest.TestCase):
 def test_allowed_urls(self):
  self.assertEqual(validate_release_url("https://github.com/file"),"https://github.com/file")
 def test_reject_http_and_lookalike(self):
  for x in ("http://github.com/a","https://github.com.evil/a","https://evil.example/a"):
   with self.subTest(url=x),self.assertRaises(ValueError):validate_release_url(x)
 def test_signed_release_manifest(self):
  key=Ed25519PrivateKey.generate()
  pub=base64.b64encode(key.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)).decode()
  item={"asset":"app.zip","setup_asset":"setup.exe","url":"https://github.com/example/repo/releases/download/v1.0.0/app.zip","size":100,"setup_size":50,"sha256":"a"*64,"setup_sha256":"b"*64}
  raw=json.dumps({"product":"NomBra Infinity","schema_version":1,"channel":"stable","platforms":{p:item for p in ("windows-x64","linux-x64","macos-arm64","macos-x64")}},sort_keys=True).encode()
  signature=base64.b64encode(key.sign(raw)).decode()
  parsed=verify_manifest(raw,signature,pub)
  self.assertEqual(parsed["channel"],"stable")
  with self.assertRaises(ValueError):verify_manifest(raw+b" ",signature,pub)
 def test_reject_missing_platform(self):
  key=Ed25519PrivateKey.generate()
  pub=base64.b64encode(key.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)).decode()
  raw=json.dumps({"product":"NomBra Infinity","schema_version":1,"channel":"stable","platforms":{}},sort_keys=True).encode()
  signature=base64.b64encode(key.sign(raw)).decode()
  with self.assertRaises(ValueError):verify_manifest(raw,signature,pub)

if __name__=="__main__":unittest.main()
