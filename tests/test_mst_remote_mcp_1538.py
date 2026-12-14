import unittest
from scripts.mst_remote_mcp_output1274 import scalar_matches, scalar_constraints, OutputDenied

class OutputIntegerMagnitudeTests(unittest.TestCase):
    def test_direct_magnitude_before_numeric_constraints(self):
        edge=1 << 14279
        for kind in ("number","integer"):
            self.assertTrue(scalar_matches(kind,edge))
            self.assertFalse(scalar_matches(kind,edge*2))
            self.assertFalse(scalar_matches(kind,-edge*2))
            with self.assertRaisesRegex(OutputDenied,"OUTPUT_SCALAR_DENIED"):
                scalar_constraints({"type":kind},edge*2)
        self.assertTrue(scalar_matches("number",1.5))
        self.assertFalse(scalar_matches("integer",True))
