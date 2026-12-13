import unittest

from scripts.mst_remote_mcp_evidence1239 import canonical_bytes, EvidenceDenied


class MetadataCanonicalIdentityTests(unittest.TestCase):
    def test_nonstring_keys_and_surrogate_scalars_denied(self):
        for obj in ({1: "fixture"}, {"nested": [{False: 1}]},
                    {"\ud800": 1}, {"value": "\udfff"}):
            with self.assertRaises(EvidenceDenied):
                canonical_bytes(obj)

    def test_valid_nested_sequences_preserve_canonical_bytes(self):
        self.assertEqual(canonical_bytes({"rows": ({"x": 1},)}), b'{"rows":[{"x":1}]}')
