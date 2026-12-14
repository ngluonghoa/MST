import unittest
from scripts.mst_remote_mcp_result1284 import text_content, ResultDenied

class TextBlockCardinalityTests(unittest.TestCase):
    def test_exact_fields_before_key_scan(self):
        self.assertEqual(text_content({"type":"text","text":"{}"}),"{}")
        for bad in ({},{"type":"text"},{"type":"text","text":"{}",**{str(i):i for i in range(1000)}}):
            with self.assertRaisesRegex(ResultDenied,"RESULT_TEXT_BLOCK_UNSUPPORTED"):
                text_content(bad)
