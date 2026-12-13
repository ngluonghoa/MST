import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_string_bounds, SchemaDenied

class DirectStringBoundProofTests(unittest.TestCase):
    def test_no_integer_rule_as_string_bound_input(self):
        schema = {"properties": {"x": {"type": "string", "minLength": 1}}}
        with self.assertRaisesRegex(SchemaDenied, "SCHEMA_RULE_TYPE_DENIED"):
            require_string_bounds(schema, (ArgumentRule("x", "integer", (1,)),))
        require_string_bounds(schema, (ArgumentRule("x", "string", ("A",)),))
