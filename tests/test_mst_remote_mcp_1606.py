import unittest
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, remote_provider, authorization_metadata


class AuthorizationMetadataWireTests(unittest.TestCase):
    def test_direct_metadata_extensions_must_be_bounded_json(self):
        p = remote_provider("SSI")
        issuer = "https://" + p.host
        valid = {"issuer": issuer, "authorization_endpoint": issuer + "/authorize",
                 "token_endpoint": issuer + "/token"}
        self.assertEqual(authorization_metadata(valid, issuer, p).issuer, issuer)
        for extra in ({"x": object()}, "é" * 12000):
            with self.assertRaises(DiscoveryError):
                authorization_metadata(dict(valid, extension=extra), issuer, p)
