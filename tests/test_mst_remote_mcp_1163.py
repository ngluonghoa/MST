import unittest

from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, remote_provider, resource_issuer

class ResourceIssuerTests(unittest.TestCase):
    def test_bound(self):
        p = remote_provider("SSI")
        self.assertEqual(resource_issuer({"resource":p.resource,
            "authorization_servers":["https://mcp.ssi.com.vn"]}, p), "https://mcp.ssi.com.vn")

    def test_denied(self):
        p = remote_provider("SSI")
        for obj in ({"resource":"https://evil.test","authorization_servers":["https://mcp.ssi.com.vn"]},
                    {"resource":p.resource,"authorization_servers":[]},
                    {"resource":p.resource,"authorization_servers":["https://evil.test"]},
                    {"resource":p.resource,"authorization_servers":["https://mcp.ssi.com.vn"]*2}):
            with self.assertRaises(DiscoveryError):
                resource_issuer(obj,p)

