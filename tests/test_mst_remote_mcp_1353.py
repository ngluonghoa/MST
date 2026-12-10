import unittest
from copy import deepcopy

from scripts.mst_remote_mcp_evidence1239 import metadata_receipt, verify_receipt, EvidenceDenied
from test_mst_remote_mcp_1239 import reader


class MetadataReceiptCanonicalBoundaryTests(unittest.TestCase):
    def test_invalid_direct_projection_returns_fixed_denial(self):
        r = metadata_receipt("DNSE", reader)
        bad = deepcopy(r)
        bad["projection"]["unreviewed"] = object()
        with self.assertRaises(EvidenceDenied):
            verify_receipt(bad, "DNSE")
        class Text(str):
            pass
        with self.assertRaises(EvidenceDenied):
            verify_receipt(dict(r, projection_sha256=Text(r["projection_sha256"])), "DNSE")
        self.assertEqual(verify_receipt(r, "DNSE")["provider"], "DNSE")
