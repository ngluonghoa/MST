import unittest
from scripts.mst_remote_mcp_result1284 import ResultDenied, text_bytes

class ResultTextBudgetTests(unittest.TestCase):
    def test_preallocation_character_limit(self):
        self.assertEqual(len(text_bytes("a"*65536)),65536)
        self.assertEqual(len(text_bytes("é"*32768)),65536)
        for text in ("","a"*65537,"é"*32769):
            with self.assertRaisesRegex(ResultDenied,"RESULT_TEXT_SIZE_DENIED"):
                text_bytes(text)
