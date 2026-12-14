import unittest
from scripts.mst_remote_mcp_output1274 import _payload_budget, OutputDenied

class OutputAggregateTextBudgetTests(unittest.TestCase):
    def test_nested_keys_and_values_share_budget(self):
        _payload_budget({"x":["a"*32767,"b"*32768]})
        for bad in ({"x":["a"*32768,"b"*32768]}, {"x":"é"*32768}):
            with self.assertRaisesRegex(OutputDenied,"OUTPUT_PAYLOAD_WIRE_DENIED"):
                _payload_budget(bad)
