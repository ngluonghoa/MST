import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, object_children
class ObjectProjectionTests(unittest.TestCase):
    def test_unselected_nested_schema(self):
        self.assertEqual(object_children({"type": "object", "properties": {"unused": {"type": "object"}}}, {}), ())
        bad = {"type": "object", "properties": {"unused": {"type": "object", "properties": {"x": object()}}}}
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_SCHEMA_BUDGET_DENIED"):
            object_children(bad, {})
