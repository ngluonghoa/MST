import unittest
from hashlib import sha256
from unittest.mock import patch
from scripts.mst_remote_mcp_schema1264 import SchemaDenied, load_reviewed_schema

class InputSchemaHashBudgetTests(unittest.TestCase):
    def test_invalid_size_never_hashed(self):
        valid=b'{"type":"object"}'
        self.assertEqual(load_reviewed_schema(valid,sha256(valid).hexdigest()),{"type":"object"})
        with patch("scripts.mst_remote_mcp_schema1264.sha256") as digest:
            for bad in (b"",b"x"*65537):
                with self.assertRaisesRegex(SchemaDenied,"SCHEMA_IDENTITY_DENIED"):
                    load_reviewed_schema(bad,"0"*64)
            digest.assert_not_called()
