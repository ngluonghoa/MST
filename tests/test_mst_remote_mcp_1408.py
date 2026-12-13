import unittest
from scripts.mst_remote_mcp_output1274 import output_kind, OutputDenied

class DirectOutputNodeTests(unittest.TestCase):
    def test_exact_node_and_key_types(self):
        class Alias(dict):
            pass
        class Key(str):
            pass
        for schema in (None, Alias(type="object"), {Key("type"): "object"}):
            with self.assertRaisesRegex(OutputDenied, "OUTPUT_NODE_DENIED"):
                output_kind(schema)
        self.assertEqual(output_kind({"type": "object"}), "object")
