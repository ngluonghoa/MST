import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, output_kind

class OutputVocabularyBudgetTests(unittest.TestCase):
    def test_exact_maximum_node_fields(self):
        self.assertEqual(output_kind({"type":"object","title":"","description":"","enum":[],
                                      "properties":{},"required":[],"additionalProperties":False}),"object")
        with self.assertRaisesRegex(OutputDenied,"OUTPUT_NODE_DENIED"):
            output_kind({"type":"object",**{str(i):i for i in range(1000)}})
