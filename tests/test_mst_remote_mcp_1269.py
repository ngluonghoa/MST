import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_string_bounds, SchemaDenied

class SchemaStringBoundsTests(unittest.TestCase):
    def test_all_reviewed_values_and_malformed_bounds(self):
        schema={"properties":{"symbol":{"type":"string","minLength":3,"maxLength":7}}}
        require_string_bounds(schema,(ArgumentRule("symbol","string",("ABC","FIXTURE")),))
        for allowed in (("AB",),("ABC","TOO-LONG")):
            with self.assertRaises(SchemaDenied):
                require_string_bounds(schema,(ArgumentRule("symbol","string",allowed),))
        for p in ({"minLength":True},{"minLength":-1},{"minLength":3,"maxLength":2}):
            with self.assertRaises(SchemaDenied):
                require_string_bounds({"properties":{"unused":dict(p,type="string")}},())
