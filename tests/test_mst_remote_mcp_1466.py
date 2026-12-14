import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, scalar_constraints

class OutputScalarUnicodeTests(unittest.TestCase):
    def test_scalar_and_enum(self):
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_SCALAR_DENIED"):
            scalar_constraints({"type":"string"}, "\ud800")
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_ENUM_DENIED"):
            scalar_constraints({"type":"string","enum":["ok","\ud800"]}, "ok")
        scalar_constraints({"type":"string"}, "ok")
