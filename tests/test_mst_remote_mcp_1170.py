import unittest

from dataclasses import replace
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, PublicClient

def fixture_client():
    return PublicClient("SSI", "https://mcp.ssi.com.vn/mcp", "https://mcp.ssi.com.vn",
        "https://mcp.ssi.com.vn/authorize", "https://mcp.ssi.com.vn/token",
        "fictional-client", "https://callback.example.test/mst/oauth")

class PublicClientTests(unittest.TestCase):
    def test_binding(self):
        c = fixture_client()
        self.assertNotIn("fictional-client", repr(c))
        for changes in ({"resource":"https://ai.vcbs.com.vn/api/mcp"},
                        {"client_id":"bad\nclient"}, {"token_endpoint":c.authorization_endpoint}):
            with self.assertRaises(OAuthDenied):
                replace(c, **changes)

