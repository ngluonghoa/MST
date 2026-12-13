import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_integer_bounds, SchemaDenied

class DirectIntegerBoundProofTests(unittest.TestCase):
    def test_no_string_rule_as_integer_bound_input(self):
        schema = {"properties": {"x": {"type": "integer", "minimum": 1}}}
        with self.assertRaisesRegex(SchemaDenied, "SCHEMA_RULE_TYPE_DENIED"):
            require_integer_bounds(schema, (ArgumentRule("x", "string", ("1",)),))
        require_integer_bounds(schema, (ArgumentRule("x", "integer", (1,)),))
