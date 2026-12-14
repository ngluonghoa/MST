import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, array_children


class DirectArrayBudgetTests(unittest.TestCase):
    def test_array_projection_shares_budget(self):
        item = {"type":"string"}
        schema = {"type":"array","items":item}
        self.assertEqual(array_children(schema, ["a","b"]), ((item,"a"),(item,"b")))
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_PAYLOAD_WIRE_DENIED"):
            array_children(schema, ["x"*40000,"y"*40000])
        with self.assertRaises(OutputDenied):
            array_children(schema, [object()])
