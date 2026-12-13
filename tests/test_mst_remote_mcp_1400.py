import unittest
from scripts.mst_remote_mcp_evidence1239 import canonical_bytes, EvidenceDenied

class CanonicalEvidencePrimitiveTests(unittest.TestCase):
    def test_reject_nonexact_nested_types(self):
        class ObjectAlias(dict):
            pass
        class ListAlias(list):
            pass
        class TextAlias(str):
            pass
        class IntAlias(int):
            pass
        for value in (ObjectAlias(a=1), ListAlias([1]), TextAlias("x"), IntAlias(1)):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_CANONICAL_DENIED"):
                canonical_bytes({"nested": value})
        self.assertEqual(canonical_bytes({"nested": [1, True, None, "x"]}), b'{"nested":[1,true,null,"x"]}')
