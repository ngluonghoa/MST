import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_property_types, SchemaDenied

class DirectPropertyTypeTests(unittest.TestCase):
    def test_exact_kind_and_property_record(self):
        class Alias(dict):
            pass
        class Text(str):
            pass
        rule = ArgumentRule("symbol", "string", ("FIXTURE",))
        for prop in (Alias(type="string"), {"type": Text("string")}, {Text("type"): "string"}):
            with self.assertRaisesRegex(SchemaDenied, "SCHEMA_PROPERTY_TYPE_DENIED"):
                require_property_types({"properties": {"symbol": prop}}, (rule,))
        require_property_types({"properties": {"symbol": {"type": "string"}}}, (rule,))
