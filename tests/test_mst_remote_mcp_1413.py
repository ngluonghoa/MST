import unittest
from scripts.mst_remote_mcp_output1274 import array_children, OutputDenied

class DirectOutputItemTests(unittest.TestCase):
    def test_item_schema_identity_even_for_empty_array(self):
        class Alias(dict):
            pass
        class Key(str):
            pass
        for item in (Alias(type="integer"), {Key("type"): "integer"}):
            with self.assertRaisesRegex(OutputDenied, "OUTPUT_ITEMS_DENIED"):
                array_children({"type": "array", "items": item}, [])
        self.assertEqual(array_children({"type": "array", "items": {"type": "integer"}}, [1]), (({"type": "integer"}, 1),))
