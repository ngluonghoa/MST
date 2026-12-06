import unittest

from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, authorization_metadata, remote_provider

class AuthorizationMetadataTests(unittest.TestCase):
    def test_exact_bound(self):
        p = remote_provider("SSI")
        issuer = "https://mcp.ssi.com.vn"
        data = {"issuer":issuer,"authorization_endpoint":issuer+"/authorize",
                "token_endpoint":issuer+"/token","registration_endpoint":issuer+"/register"}
        self.assertEqual(authorization_metadata(data,issuer,p).registration_endpoint,issuer+"/register")
        for bad in (dict(data,issuer=issuer+"/"),dict(data,token_endpoint="https://evil.test/token"),
                    dict(data,registration_endpoint=None),dict(data,token_endpoint=issuer+"/authorize")):
            with self.assertRaises(DiscoveryError):
                authorization_metadata(bad,issuer,p)

