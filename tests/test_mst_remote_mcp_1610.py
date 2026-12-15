import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, canonical_bytes


class EvidenceWirePreflightTests(unittest.TestCase):
    def test_punctuation_and_scalar_bytes_are_counted_before_serialization(self):
        import json
        original = json.dumps
        def guarded(value, *args, **kwargs):
            if type(value) is dict:
                self.fail("oversized evidence reached whole-object serialization")
            return original(value, *args, **kwargs)
        with patch("scripts.mst_remote_mcp_evidence1239.json.dumps", side_effect=guarded):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_CANONICAL_DENIED"):
                canonical_bytes({"x": [False] * 15000})
        self.assertEqual(canonical_bytes({"x": [False, 1.25]}), b'{"x":[false,1.25]}')
