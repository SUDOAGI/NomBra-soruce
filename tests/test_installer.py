import unittest
from installer.network_security import validate_release_url
class InstallerTests(unittest.TestCase):
 def test_allowed_urls(self):
  self.assertEqual(validate_release_url("https://github.com/file"),"https://github.com/file")
 def test_reject_http_and_lookalike(self):
  for x in ("http://github.com/a","https://github.com.evil/a","https://evil.example/a"):
   with self.subTest(url=x),self.assertRaises(ValueError):validate_release_url(x)
if __name__=="__main__":unittest.main()
