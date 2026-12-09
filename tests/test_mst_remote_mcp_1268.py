import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_property_types, SchemaDenied

class SchemaTypeTests(unittest.TestCase):
    def test_primitive_subset_and_unsupported_constraints(self):
        r=ArgumentRule("symbol","string",("FIXTURE",))
        require_property_types({"properties":{"symbol":{"type":"string"}}},(r,))
        for prop in ({"type":"integer"},{"type":["string","null"]},{"type":"string","pattern":"x"},{"type":"object"},{"type":"string","minimum":1}):
            with self.assertRaises(SchemaDenied):
                require_property_types({"properties":{"symbol":prop}},(r,))
        with self.assertRaises(SchemaDenied):
            require_property_types({"properties":{"unused":{"type":"array"}}},())
