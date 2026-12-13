import unittest

from scripts.mst_remote_mcp_discovery1159 import authorization_metadata, discovery_provider, DiscoveryError


class IssuerMetadataIdentityTests(unittest.TestCase):
    def test_equal_subclass_issuer_and_nonobject_denied(self):
        class Text(str):
            pass

        p = discovery_provider("DNSE")
        issuer = "https://mcp.dnse.com.vn"
        good = {"issuer": issuer, "authorization_endpoint": issuer + "/authorize",
                "token_endpoint": issuer + "/token"}
        for bad in ([], dict(good, issuer=Text(issuer))):
            with self.assertRaises(DiscoveryError):
                authorization_metadata(bad, issuer, p)
        self.assertEqual(authorization_metadata(good, issuer, p).issuer, issuer)
