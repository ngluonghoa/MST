import unittest
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, canonical_bytes

class EvidenceObjectRootTests(unittest.TestCase):
    def test_exact_object_root(self):
        class Mapping(dict):
            pass
        for value in ([], (), None, Mapping()):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_CANONICAL_DENIED"):
                canonical_bytes(value)
        self.assertEqual(canonical_bytes({}), b"{}")
