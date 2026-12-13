import unittest
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, canonical_bytes

class EvidenceTextBudgetTests(unittest.TestCase):
    def test_cumulative_text_budget(self):
        self.assertEqual(canonical_bytes({"a": "b"}), b'{"a":"b"}')
        for value in ({"x": "a"*65536}, {"x"*65537: 1}, {"a": ["x"*33000]*2}):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_CANONICAL_DENIED"):
                canonical_bytes(value)
