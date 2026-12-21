import tempfile,unittest
from pathlib import Path
from nombra.database import Store
class DatabaseTests(unittest.TestCase):
 def test_metadata_is_decoded_and_audit_verifies(self):
  with tempfile.TemporaryDirectory() as d:
   s=Store(Path(d)/"db.sqlite3")
   s.add_host({"id":"x","name":"Host","provider":"proxmox","address":"host","port":8006,"metadata":{"demo":True}})
   self.assertTrue(s.host("x")["metadata"]["demo"]);self.assertTrue(s.verify_audit());s.close()
 def test_wal_and_vm_rows(self):
  with tempfile.TemporaryDirectory() as d:
   s=Store(Path(d)/"db.sqlite3")
   s.add_host({"id":"x","name":"Host","provider":"proxmox","address":"host","port":8006})
   try:
    s.replace_vms("x",[{"id":"1","name":"test"}])
    self.assertEqual(s.vms()[0]["vm_id"],"1")
   finally:s.close()
if __name__=="__main__":unittest.main()
