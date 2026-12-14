import unittest
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, SelectedMetadata, public_projection

class DirectEvidenceNestedTests(unittest.TestCase):
    def test_ignored_nested_nonjson_value_denied(self):
        p = "https://mcp.ssi.com.vn"
        r = SelectedMetadata(p+"/.well-known/oauth-protected-resource/mcp",
                             {"resource":p+"/mcp","authorization_servers":[p]})
        a = SelectedMetadata(p+"/.well-known/oauth-authorization-server",
                             {"issuer":p,"authorization_endpoint":p+"/authorize","token_endpoint":p+"/token"})
        self.assertEqual(public_projection("SSI", r, a)["status"], "PUBLIC_METADATA_ONLY")
        for bad in (SelectedMetadata(r.url, dict(r.metadata, unused={1:"value"})),
                    SelectedMetadata(a.url, dict(a.metadata, unused=object()))):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_SOURCE_DENIED"):
                public_projection("SSI", bad if bad.url == r.url else r, bad if bad.url == a.url else a)
