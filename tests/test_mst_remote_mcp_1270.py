import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_integer_bounds, SchemaDenied

class SchemaIntegerBoundsTests(unittest.TestCase):
    def test_inclusive_limits_and_malformed_bounds(self):
        schema={"properties":{"limit":{"type":"integer","minimum":1,"maximum":10}}}
        require_integer_bounds(schema,(ArgumentRule("limit","integer",(1,10)),))
        for allowed in ((0,1),(10,11)):
            with self.assertRaises(SchemaDenied):
                require_integer_bounds(schema,(ArgumentRule("limit","integer",allowed),))
        for p in ({"minimum":False},{"maximum":1.5},{"minimum":2,"maximum":1},{"minimum":None}):
            with self.assertRaises(SchemaDenied):
                require_integer_bounds({"properties":{"unused":dict(p,type="integer")}},())
