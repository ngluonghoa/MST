import unittest
from hashlib import sha256

from scripts.mst_remote_mcp_runtime1189 import encode_message
from scripts.mst_remote_mcp_schema1264 import load_reviewed_schema, SchemaDenied


class InputSchemaDigestTypeTests(unittest.TestCase):
    def test_digest_subclass_cannot_override_exact_comparison(self):
        class Forged(str):
            def __eq__(self, other):
                return True

            def __ne__(self, other):
                return False

        b = encode_message({"type": "object"})
        with self.assertRaises(SchemaDenied):
            load_reviewed_schema(b, Forged("0" * 64))
        self.assertEqual(load_reviewed_schema(b, sha256(b).hexdigest()), {"type": "object"})
