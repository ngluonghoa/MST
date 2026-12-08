import unittest
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, discover_provider, discovery_provider, remote_provider,
    require_provider_url,
)

class DNSEDiscoveryTests(unittest.TestCase):
    def test_documented_discovery_pin_without_runtime_authority(self):
        p=discovery_provider("DNSE")
        self.assertEqual(p.resource,"https://mcp.dnse.com.vn/mcp")
        self.assertEqual(p.host,"mcp.dnse.com.vn")
        # G68 permits a pinned offline intent, not a live MCP dispatch.
        from unittest.mock import patch
        from scripts.mst_remote_mcp_discovery1159 import fetch_metadata
        self.assertEqual(remote_provider("DNSE"), p)
        for name in ("dnse", "UNKNOWN"):
            with self.assertRaises(DiscoveryError):
                remote_provider(name)
        with patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection") as factory:
            with self.assertRaisesRegex(DiscoveryError, "^METADATA_PATH_DENIED$"):
                fetch_metadata(p.resource, p)
            factory.assert_not_called()
        with self.assertRaises(DiscoveryError):
            require_provider_url("https://evil.example/mcp",p)

    def test_same_host_fixture_is_metadata_only(self):
        calls=[]
        def reader(url,p):
            calls.append(url)
            if len(calls)==1:
                return {"resource":p.resource,"authorization_servers":["https://mcp.dnse.com.vn"]}
            return {"issuer":"https://mcp.dnse.com.vn","authorization_endpoint":"https://mcp.dnse.com.vn/authorize","token_endpoint":"https://mcp.dnse.com.vn/token"}
        r=discover_provider("DNSE",reader)
        self.assertEqual(calls,["https://mcp.dnse.com.vn/.well-known/oauth-protected-resource/mcp","https://mcp.dnse.com.vn/.well-known/oauth-authorization-server"])
        self.assertEqual(r["status"],"METADATA_ONLY_UNVERIFIED")
        for k in ("authenticated","live_market_data_read","retention_authorized","cache_publication_authorized","trading_authorized"):
            self.assertFalse(r[k])

    def test_cross_host_is_not_silently_trusted(self):
        def reader(url,p):
            return {"resource":p.resource,"authorization_servers":["https://other.example"]}
        self.assertEqual(discover_provider("DNSE",reader)["reason"],"URL_DENIED")
