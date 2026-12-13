import unittest
from scripts.mst_remote_mcp_result1284 import ResultDenied, text_content

class DirectTextWireTests(unittest.TestCase):
    def test_invalid_text_never_returned(self):
        for value, diagnostic in (("", "RESULT_TEXT_SIZE_DENIED"), ("x"*65537, "RESULT_TEXT_SIZE_DENIED"),
                                  ("\ud800", "RESULT_TEXT_DENIED")):
            with self.assertRaisesRegex(ResultDenied, diagnostic):
                text_content({"type":"text","text":value})
        self.assertEqual(text_content({"type":"text","text":"{}"}), "{}")
