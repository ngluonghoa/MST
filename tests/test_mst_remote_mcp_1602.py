import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, scalar_constraints


class NumericEnumMagnitudeTests(unittest.TestCase):
    def test_aggregate_enum_work_budget(self):
        for kind in ("integer", "number"):
            small = [(1 << 1023) + n for n in range(100)]
            scalar_constraints({"type": kind, "enum": small}, small[0])
            big = [(1 << 4095) + n for n in range(100)]
            with self.assertRaisesRegex(OutputDenied, "OUTPUT_ENUM_DENIED"):
                scalar_constraints({"type": kind, "enum": big}, big[0])
