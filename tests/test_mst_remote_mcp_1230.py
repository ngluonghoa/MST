import unittest
from scripts.mst_remote_mcp_discovery1159 import *
class DnsePinTests(unittest.TestCase):
    def test_dnse_pin_and_cross_host_rejection(self):
        p=remote_provider("DNSE")
        self.assertEqual(p.resource,"https://mcp.dnse.com.vn/mcp")
        self.assertEqual(p,discovery_provider("DNSE"))
        for u in ("https://mcp.ssi.com.vn/mcp","https://mcp.dnse.com.vn:443/mcp","https://mcp.dnse.com.vn/../mcp"):
            with self.assertRaises(DiscoveryError):
                require_provider_url(u,p)
