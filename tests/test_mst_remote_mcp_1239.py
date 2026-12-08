import unittest
from scripts.mst_remote_mcp_evidence1239 import *
from test_mst_remote_mcp_1233 import raw
def reader(url,p):
    r,a=raw()
    if url.endswith("oauth-protected-resource/mcp"):
        raise MetadataNotFound("METADATA_NOT_FOUND")
    return r if "oauth-protected-resource" in url else a
class SelectedMetadataTests(unittest.TestCase):
    def test_exact_fallback(self):
        r,a=selected_public_metadata("DNSE",reader)
        self.assertTrue(r.url.endswith("oauth-protected-resource"))
        self.assertIn("oauth-authorization-server",a.url)
    def test_denied_does_not_fallback(self):
        calls=[]
        def deny(url,p):
            calls.append(url)
            raise DiscoveryError("METADATA_HTTP_DENIED")
        with self.assertRaises(DiscoveryError):
            selected_public_metadata("DNSE",deny)
        self.assertEqual(len(calls),1)
