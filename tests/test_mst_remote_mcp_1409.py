import unittest
from scripts.mst_remote_mcp_output1274 import output_kind, OutputDenied

class DirectOutputKindTests(unittest.TestCase):
    def test_kind_alias_cannot_select_vocabulary(self):
        class Alias(str):
            pass
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_VOCABULARY_DENIED"):
            output_kind({"type": Alias("integer")})
        self.assertEqual(output_kind({"type": "integer"}), "integer")
