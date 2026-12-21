import tempfile,unittest
from pathlib import Path
from nombra.database import Store
from nombra.security import SessionManager,safe_host
class CoreTests(unittest.TestCase):
 def test_audit_chain(self):
  with tempfile.TemporaryDirectory() as d:
   s=Store(Path(d)/"x.db");s.audit("test","action","host","ok");self.assertTrue(s.verify_audit());s.close()
 def test_session(self):
  s=SessionManager();self.assertTrue(s.valid(s.token));self.assertFalse(s.valid("invalid"))
 def test_host_validation(self):
  self.assertEqual(safe_host("hv.example"),"hv.example")
  with self.assertRaises(ValueError):safe_host("https://host/path")
if __name__=="__main__":unittest.main()
