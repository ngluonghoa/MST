import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, object_children

class OutputSchemaFieldUnicodeTests(unittest.TestCase):
    def test_schema_field_names(self):
        for schema in (
            {"type":"object","properties":{"\ud800":{"type":"string"}}},
            {"type":"object","required":["\ud800"]},
        ):
            with self.assertRaisesRegex(OutputDenied, "OUTPUT_OBJECT_SHAPE_DENIED"):
                object_children(schema, {})
        self.assertEqual(object_children({"type":"object"}, {}), ())
