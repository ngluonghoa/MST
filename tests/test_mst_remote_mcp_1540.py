import unittest
from scripts.mst_remote_mcp_output1274 import _array_shape, OutputDenied

class ArrayItemPreflightCardinalityTests(unittest.TestCase):
    def test_item_node_budget(self):
        good={"type":"integer","minimum":0}
        self.assertEqual(_array_shape({"type":"array","items":good}),(good,None,None))
        with self.assertRaisesRegex(OutputDenied,"OUTPUT_ITEMS_DENIED"):
            _array_shape({"type":"array","items":{"type":"integer",**{str(i):i for i in range(1000)}}})
