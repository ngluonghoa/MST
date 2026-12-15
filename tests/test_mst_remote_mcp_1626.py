import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, array_children
class ArrayProjectionTests(unittest.TestCase):
    def test_empty_array_item_schema(self):
        self.assertEqual(array_children({"type": "array", "items": {"type": "object"}}, []), ())
        bad = {"type": "array", "items": {"type": "object", "properties": {"x": object()}}}
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_SCHEMA_BUDGET_DENIED"):
            array_children(bad, [])
