import unittest

from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, MetadataNotFound, discover_provider,
)

class DiscoveryReceiptTests(unittest.TestCase):
    def test_fallback_only_absent_and_never_grants(self):
        calls = []
        def reader(url,p):
            calls.append(url)
            if url.endswith("/oauth-protected-resource/mcp"):
                raise MetadataNotFound("METADATA_NOT_FOUND")
            if url.endswith("/oauth-protected-resource"):
                return {"resource":p.resource,"authorization_servers":["https://mcp.ssi.com.vn"]}
            return {"issuer":"https://mcp.ssi.com.vn","authorization_endpoint":"https://mcp.ssi.com.vn/a",
                    "token_endpoint":"https://mcp.ssi.com.vn/t","grant_types_supported":["refresh_token"]}
        r = discover_provider("SSI",reader)
        self.assertEqual(len(calls),3)
        self.assertEqual(r["status"],"METADATA_ONLY_UNVERIFIED")
        self.assertTrue(r["advertised"]["refresh_token"])
        for k in ("authenticated","live_market_data_read","retention_authorized","cache_publication_authorized","trading_authorized"):
            self.assertFalse(r[k])

    def test_no_unknown_provider_or_secret_error(self):
        def reader(url,p):
            raise DiscoveryError("sensitive remote text")
        self.assertEqual(discover_provider("UNKNOWN",reader)["reason"],"PROVIDER_ENDPOINT_UNVERIFIED")
        self.assertEqual(discover_provider("DNSE",reader)["reason"],"DISCOVERY_UNVERIFIED")
        self.assertEqual(discover_provider("SSI",reader)["reason"],"DISCOVERY_UNVERIFIED")

