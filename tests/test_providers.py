import unittest
from providers.registry import get_provider
from providers.base import ProviderError
class ProviderTests(unittest.TestCase):
 def test_registry(self):
  self.assertIsNotNone(get_provider("proxmox"))
  with self.assertRaises(ValueError):get_provider("made_up")
 def test_proxmox_requires_token(self):
  with self.assertRaises(ProviderError):get_provider("proxmox").client({"address":"127.0.0.1","port":8006},{})
if __name__=="__main__":unittest.main()
