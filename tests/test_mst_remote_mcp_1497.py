import unittest
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, remote_provider, issuer_metadata_urls

class IssuerCandidateBudgetTests(unittest.TestCase):
    def test_expansion_respects_wire_limit(self):
        p = remote_provider("SSI")
        origin = "https://"+p.host
        self.assertEqual(len(issuer_metadata_urls(origin,p)),2)
        issuer = origin+"/"+("a"*(2048-len(origin)-1))
        self.assertEqual(len(issuer),2048)
        with self.assertRaisesRegex(DiscoveryError,"URL_DENIED"):
            issuer_metadata_urls(issuer,p)
