import unittest
from scripts.mst_remote_mcp_output1274 import scalar_constraints, OutputDenied

class DirectOutputEnumTests(unittest.TestCase):
    def test_exact_enum_list(self):
        class Alias(list):
            pass
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_ENUM_DENIED"):
            scalar_constraints({"type": "integer", "enum": Alias([1])}, 1)
        scalar_constraints({"type": "integer", "enum": [1]}, 1)
