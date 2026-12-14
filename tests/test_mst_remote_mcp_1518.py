import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, scalar_constraints

class OutputEnumBudgetTests(unittest.TestCase):
    def test_aggregate_string_enum_limit(self):
        a,b="a"*32768,"b"*32768
        scalar_constraints({"type":"string","enum":[a,b]},a)
        with self.assertRaisesRegex(OutputDenied,"OUTPUT_ENUM_DENIED"):
            scalar_constraints({"type":"string","enum":[a,b+"x"]},a)
