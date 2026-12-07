import unittest
from scripts.mst_remote_mcp_discovery1159 import *
P=remote_provider("SSI")
HOST="https://mcp.ssi.com.vn"

class ProviderPinTests(unittest.TestCase):
    def test_forged_pin_never_network(self):
        from unittest.mock import patch
        fake=RemoteProvider("SSI","https://evil.example/mcp","evil.example")
        with patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection") as factory:
            with self.assertRaises(DiscoveryError):
                fetch_metadata("https://evil.example/.well-known/oauth-protected-resource",fake)
            factory.assert_not_called()
