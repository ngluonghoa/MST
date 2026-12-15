import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, scalar_constraints
class ScalarSchemaWireTests(unittest.TestCase):
    def test_aggregate_escaped_annotations_and_enum(self):
        scalar_constraints({"type": "string", "title": "ok", "enum": ["a"]}, "a")
        schema = {"type": "string", "title": chr(1) * 4096,
                  "description": chr(1) * 4096, "enum": ["a", chr(1) * 3000]}
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_SCHEMA_BUDGET_DENIED"):
            scalar_constraints(schema, "a")
