import unittest
from scripts.mst_remote_mcp_output1274 import output_kind, OutputDenied

class OutputAnnotationByteBudgetTests(unittest.TestCase):
    def test_utf8_boundary(self):
        for key in ("title","description"):
            self.assertEqual(output_kind({"type":"string",key:"é"*2048}),"string")
            with self.assertRaisesRegex(OutputDenied,"OUTPUT_ANNOTATION_DENIED"):
                output_kind({"type":"string",key:"é"*2049})
