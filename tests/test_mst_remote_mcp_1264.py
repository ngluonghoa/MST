import unittest
from hashlib import sha256
from scripts.mst_remote_mcp_runtime1189 import encode_message, tools_page
from scripts.mst_remote_mcp_schema1264 import schema_rows

class SchemaPageTests(unittest.TestCase):
    def test_correlated_exact_canonical_bytes(self):
        schema={"type":"object","properties":{"symbol":{"type":"string"}}}
        body=encode_message({"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"fixture.read","inputSchema":schema}]}})
        rows=schema_rows(body,2)
        self.assertEqual(rows,(("fixture.read",encode_message(schema)),))
        self.assertEqual(sha256(rows[0][1]).hexdigest(),tools_page(body,2)[0][0].schema_sha256)
        with self.assertRaises(ValueError):
            schema_rows(body,3)
