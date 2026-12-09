import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_enum_values, SchemaDenied

class SchemaEnumTests(unittest.TestCase):
    def test_typed_enum_subset_and_invalid_enum(self):
        schema={"properties":{"limit":{"type":"integer","enum":[1,2,3]}}}
        require_enum_values(schema,(ArgumentRule("limit","integer",(1,3)),))
        with self.assertRaises(SchemaDenied):
            require_enum_values(schema,(ArgumentRule("limit","integer",(1,4)),))
        for enum in ([],[True,2],[1,1],[1.0],[{}],None):
            with self.assertRaises(SchemaDenied):
                require_enum_values({"properties":{"limit":{"type":"integer","enum":enum}}},())
