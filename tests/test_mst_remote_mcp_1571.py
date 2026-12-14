import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, canonical_bytes


class CanonicalUtf8BudgetTests(unittest.TestCase):
    def test_aggregate_utf8_budget_before_serialization(self):
        self.assertEqual(canonical_bytes({"x":"ok"}),b'{"x":"ok"}')
        with patch("scripts.mst_remote_mcp_evidence1239.json.dumps",side_effect=AssertionError("serialize")):
            with self.assertRaisesRegex(EvidenceDenied,"METADATA_CANONICAL_DENIED"):
                canonical_bytes({"a":chr(233)*20000,"b":chr(233)*20000})
