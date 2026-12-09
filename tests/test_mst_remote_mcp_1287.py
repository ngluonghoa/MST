import unittest
from scripts.mst_remote_mcp_result1284 import text_content, ResultDenied

class TextBlockTests(unittest.TestCase):
    def test_text_only_no_unreviewed_block_fields(self):
        self.assertEqual(text_content({"type":"text","text":"{}"}),"{}")
        for block in ({"type":"image","data":"x"},{"type":"text","text":7},
                      {"type":"text","text":"{}","annotations":{}},{"type":"text"}):
            with self.assertRaises(ResultDenied):
                text_content(block)
