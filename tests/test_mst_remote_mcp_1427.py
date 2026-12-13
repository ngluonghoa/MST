import unittest
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, advertised_capabilities, DiscoveryError

class DirectCapabilityKeyTests(unittest.TestCase):
    def test_exact_keys_before_capability_inference(self):
        class Key(str):
            pass
        e = AuthorizationMetadata("https://example.test", "https://example.test/a", "https://example.test/t", None)
        with self.assertRaisesRegex(DiscoveryError, "AUTHORIZATION_CAPABILITY_INVALID"):
            advertised_capabilities({Key("grant_types_supported"): ["refresh_token"]}, e)
        self.assertTrue(advertised_capabilities({"grant_types_supported": ["refresh_token"]}, e).refresh_token)
