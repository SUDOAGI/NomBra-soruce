import tempfile,unittest
from pathlib import Path
from nombra.database import Store
class AlertDeduplicationTests(unittest.TestCase):
 def test_active_alert_is_not_duplicated_by_each_sample(self):
  with tempfile.TemporaryDirectory() as d:
   s=Store(Path(d)/"nombra.sqlite3");first=s.add_alert("host-1","warning","CPU usage high","CPU at 93%");second=s.add_alert("host-1","warning","CPU usage high","CPU at 95%")
   self.assertEqual(first,second);self.assertEqual(len(s.alerts()),1);self.assertEqual(s.alerts()[0]["message"],"CPU at 95%");s.ack_alert(first)
   third=s.add_alert("host-1","warning","CPU usage high","CPU at 96%");self.assertNotEqual(first,third);self.assertEqual(len(s.alerts()),2);s.close()
if __name__=="__main__":unittest.main()
