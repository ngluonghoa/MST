import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_enum_values, SchemaDenied

class DirectEnumProofTests(unittest.TestCase):
    def test_exact_enum_list_and_rule_type(self):
        class Alias(list):
            pass
        rule = ArgumentRule("x", "integer", (1,))
        with self.assertRaisesRegex(SchemaDenied, "SCHEMA_ENUM_DENIED"):
            require_enum_values({"properties": {"x": {"type": "integer", "enum": Alias([1])}}}, (rule,))
        schema = {"properties": {"x": {"type": "integer", "enum": [1]}}}
        with self.assertRaisesRegex(SchemaDenied, "SCHEMA_RULE_TYPE_DENIED"):
            require_enum_values(schema, (ArgumentRule("x", "string", ("1",)),))
        require_enum_values(schema, (rule,))
