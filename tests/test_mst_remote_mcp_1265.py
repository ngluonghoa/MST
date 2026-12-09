import unittest
from hashlib import sha256
from scripts.mst_remote_mcp_runtime1189 import encode_message
from scripts.mst_remote_mcp_schema1264 import load_reviewed_schema, SchemaDenied

class SchemaRootTests(unittest.TestCase):
    def test_canonical_identity_and_fail_closed_root(self):
        b=encode_message({"type":"object"})
        self.assertEqual(load_reviewed_schema(b,sha256(b).hexdigest()),{"type":"object"})
        for bad in ({"type":"array"},{"type":"object","allOf":[]},{"type":"object","properties":{"bad name":{}}}):
            raw=encode_message(bad)
            with self.assertRaises(SchemaDenied):
                load_reviewed_schema(raw,sha256(raw).hexdigest())
        with self.assertRaises(SchemaDenied):
            load_reviewed_schema(b,"0"*64)
