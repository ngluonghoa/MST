import unittest
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, canonical_bytes

class EvidenceWireBudgetTests(unittest.TestCase):
    def test_wire_size_exact_boundary(self):
        self.assertEqual(len(canonical_bytes({"v":"x"*65528})), 65536)
        with self.assertRaisesRegex(EvidenceDenied, "METADATA_CANONICAL_DENIED"):
            canonical_bytes({"v":"x"*65529})
