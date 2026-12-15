import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, scalar_constraints
class EnumWireTests(unittest.TestCase):
    def test_escaped_enum(self):
        scalar_constraints({"type": "string", "enum": ["ok"]}, "ok")
        value = "é" * 12000
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_ENUM_DENIED"):
            scalar_constraints({"type": "string", "enum": [value]}, value)
