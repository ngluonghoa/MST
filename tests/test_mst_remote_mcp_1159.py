import unittest

from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, remote_provider

class RemoteProviderTests(unittest.TestCase):
    def test_pins(self):
        self.assertEqual(remote_provider("SSI").resource, "https://mcp.ssi.com.vn/mcp")
        self.assertEqual(remote_provider("VCBS").resource, "https://ai.vcbs.com.vn/api/mcp")

    def test_unverified_provider(self):
        for name in ("dnse", "ssi", "UNKNOWN"):
            with self.assertRaisesRegex(DiscoveryError, "PROVIDER_ENDPOINT_UNVERIFIED"):
                remote_provider(name)

