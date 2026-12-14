import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, object_children


class DirectOutputIntegerBudgetTests(unittest.TestCase):
    def test_ignored_nested_integers_share_wire_budget(self):
        schema = {"type": "object", "properties": {"n": {"type": "integer"}}}
        value = 1 << 1023
        self.assertEqual(object_children(schema, {"n": 1, "extra": [-value] * 100}), (({"type": "integer"}, 1),))
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_PAYLOAD_WIRE_DENIED"):
            object_children(schema, {"n": 1, "extra": [-value] * 220})
