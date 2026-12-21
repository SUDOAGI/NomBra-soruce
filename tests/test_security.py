import unittest
from nombra.security import SessionManager,safe_host,safe_name
class SecurityTests(unittest.TestCase):
 def test_session(self):
  s=SessionManager();self.assertTrue(s.valid(s.token));self.assertFalse(s.valid("bad"))
 def test_host(self):
  self.assertEqual(safe_host("hv.example"),"hv.example")
  for x in ("http://hv","hv/path","hv name",""): 
   with self.subTest(x=x),self.assertRaises(ValueError):safe_host(x)
 def test_name(self):
  self.assertEqual(safe_name("Host-1"),"Host-1")
  with self.assertRaises(ValueError):safe_name("bad\nname")
if __name__=="__main__":unittest.main()
