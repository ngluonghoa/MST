import unittest

from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, remote_provider, require_provider_url

class RemoteUrlTests(unittest.TestCase):
    def test_accept_exact(self):
        p = remote_provider("SSI")
        self.assertEqual(require_provider_url(p.resource, p), p.resource)

    def test_reject_unsafe(self):
        p = remote_provider("SSI")
        for value in ("http://mcp.ssi.com.vn/mcp", "https://evil.test/mcp",
                      "https://mcp.ssi.com.vn:443/mcp", "https://a@mcp.ssi.com.vn/mcp",
                      "https://mcp.ssi.com.vn/%2e", "https://mcp.ssi.com.vn/a/../b",
                      "https://mcp.ssi.com.vn/mcp?", "https://mcp.ssi.com.vn/mcp#",
                      "https://mcp.ssi.com.vn/a\nb"):
            with self.subTest(value=value), self.assertRaises(DiscoveryError):
                require_provider_url(value, p)

