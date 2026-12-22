import tempfile,unittest
from pathlib import Path
from nombra.credential_vault import CredentialVault,VaultLockedError
class CredentialVaultTests(unittest.TestCase):
 def test_encrypts_persists_and_requires_unlock(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"credentials.vault";v=CredentialVault(p);v.initialize("correct horse battery staple");v.set("host-1",{"username":"admin","password":"ultra-secret"})
   raw=p.read_text();self.assertNotIn("ultra-secret",raw);self.assertNotIn("admin",raw);v.lock()
   with self.assertRaises(VaultLockedError):v.get("host-1")
   reopened=CredentialVault(p)
   with self.assertRaises(ValueError):reopened.unlock("wrong passphrase value")
   reopened.unlock("correct horse battery staple");self.assertEqual(reopened.get("host-1"),{"username":"admin","password":"ultra-secret"})
 def test_delete_and_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   v=CredentialVault(Path(d)/"credentials.vault");v.initialize("a sufficiently long passphrase");v.set("host-1",{"password":"secret"})
   with self.assertRaises(ValueError):v.initialize("another sufficiently long passphrase")
   v.delete("host-1");self.assertEqual(v.get("host-1"),{})
 def test_rejects_short_passphrase_and_unknown_fields(self):
  with tempfile.TemporaryDirectory() as d:
   v=CredentialVault(Path(d)/"credentials.vault")
   with self.assertRaises(ValueError):v.initialize("short")
   v.initialize("a sufficiently long passphrase")
   with self.assertRaises(ValueError):v.set("host-1",{"password":"secret","arbitrary":"data"})
if __name__=="__main__":unittest.main()
