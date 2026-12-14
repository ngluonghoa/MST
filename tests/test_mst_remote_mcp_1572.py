import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, canonical_bytes


class CanonicalIntegerBudgetTests(unittest.TestCase):
    def test_magnitude_denied_before_serialization(self):
        self.assertEqual(canonical_bytes({"x":123}),b'{"x":123}')
        with patch("scripts.mst_remote_mcp_evidence1239.json.dumps",side_effect=AssertionError("serialize")):
            with self.assertRaisesRegex(EvidenceDenied,"METADATA_CANONICAL_DENIED"):
                canonical_bytes({"x":1 << 300000})
