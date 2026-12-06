import unittest

from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, issuer_metadata_urls, remote_provider

class IssuerMetadataUrlTests(unittest.TestCase):
    def test_path_order(self):
        p = remote_provider("VCBS")
        self.assertEqual(issuer_metadata_urls("https://ai.vcbs.com.vn/auth", p), (
            "https://ai.vcbs.com.vn/.well-known/oauth-authorization-server/auth",
            "https://ai.vcbs.com.vn/.well-known/openid-configuration/auth",
            "https://ai.vcbs.com.vn/auth/.well-known/openid-configuration",
        ))

    def test_root_dedup_and_wrong_host(self):
        p = remote_provider("SSI")
        self.assertEqual(len(issuer_metadata_urls("https://mcp.ssi.com.vn", p)), 2)
        with self.assertRaises(DiscoveryError):
            issuer_metadata_urls("https://evil.test", p)

