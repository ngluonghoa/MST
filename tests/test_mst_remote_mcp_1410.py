import unittest
from scripts.mst_remote_mcp_output1274 import output_kind, OutputDenied

class DirectOutputAnnotationTests(unittest.TestCase):
    def test_exact_unicode_annotations(self):
        class Alias(str):
            pass
        for value in (Alias("fixture"), chr(0xD800)):
            with self.assertRaisesRegex(OutputDenied, "OUTPUT_ANNOTATION_DENIED"):
                output_kind({"type": "string", "title": value})
        self.assertEqual(output_kind({"type": "string", "description": "fixture"}), "string")
