import unittest
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, canonical_bytes

class EvidenceNodeBudgetTests(unittest.TestCase):
    def test_expanded_nodes_bounded(self):
        with self.assertRaisesRegex(EvidenceDenied, "METADATA_CANONICAL_DENIED"):
            canonical_bytes({"v":[None]*65535})
        self.assertEqual(canonical_bytes({"v":[None]}), b'{"v":[null]}')
