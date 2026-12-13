import unittest
from scripts.mst_remote_mcp_discovery1159 import remote_provider, authorization_metadata, DiscoveryError

class DirectIssuerKeyTests(unittest.TestCase):
    def test_exact_keys_before_endpoint_qualification(self):
        class Key(str):
            pass
        p = remote_provider("DNSE")
        issuer = "https://" + p.host
        data = {"issuer": issuer, "authorization_endpoint": issuer + "/a", "token_endpoint": issuer + "/t"}
        bad = dict(data)
        del bad["issuer"]
        bad[Key("issuer")] = issuer
        with self.assertRaisesRegex(DiscoveryError, "METADATA_OBJECT_REQUIRED"):
            authorization_metadata(bad, issuer, p)
        self.assertEqual(authorization_metadata(data, issuer, p).issuer, issuer)
