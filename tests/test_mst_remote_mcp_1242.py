import unittest
from scripts.mst_remote_mcp_evidence1239 import *
from test_mst_remote_mcp_1239 import reader
SHA="a"*40
class BundleTests(unittest.TestCase):
    def test_identity_and_provider_completeness(self):
        def dnse_only(url,p):
            if p.name!="DNSE": raise DiscoveryError("METADATA_HTTP_DENIED")
            return reader(url,p)
        b=build_bundle(123,1,SHA,dnse_only)
        result=verify_bundle(canonical_bytes(b),123,1,SHA)
        self.assertEqual([x["provider"] for x in result],["SSI","DNSE","VCBS"])
        with self.assertRaises(EvidenceDenied):
            verify_bundle(canonical_bytes(b),124,1,SHA)
        b["providers"].reverse()
        with self.assertRaises(EvidenceDenied):
            verify_bundle(canonical_bytes(b),123,1,SHA)
