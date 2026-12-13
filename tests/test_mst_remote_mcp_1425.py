import unittest
from scripts.mst_remote_mcp_discovery1159 import remote_provider, resource_issuer, DiscoveryError

class DirectResourceKeyTests(unittest.TestCase):
    def test_exact_keys_before_selection(self):
        class Key(str):
            pass
        p = remote_provider("DNSE")
        issuer = "https://" + p.host
        with self.assertRaisesRegex(DiscoveryError, "METADATA_OBJECT_REQUIRED"):
            resource_issuer({Key("resource"): p.resource, "authorization_servers": [issuer]}, p)
        self.assertEqual(resource_issuer({"resource": p.resource, "authorization_servers": [issuer]}, p), issuer)
