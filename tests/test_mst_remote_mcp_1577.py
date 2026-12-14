import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, canonical_bytes


class MetadataEscapeBudgetTests(unittest.TestCase):
    def test_escape_expansion_before_dumps(self):
        self.assertEqual(canonical_bytes({"x": "\u00e9"}), b'{"x":"\\u00e9"}')
        self.assertEqual(canonical_bytes({"x": "\n"}), b'{"x":"\\n"}')
        with patch("scripts.mst_remote_mcp_evidence1239.json.dumps") as dumps:
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_CANONICAL_DENIED"):
                canonical_bytes({"x": "\u00e9" * 11000})
            dumps.assert_not_called()
