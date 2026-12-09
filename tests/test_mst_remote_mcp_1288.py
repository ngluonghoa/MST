import unittest
from scripts.mst_remote_mcp_result1284 import text_bytes, ResultDenied

class ResultTextBytesTests(unittest.TestCase):
    def test_utf8_and_byte_limits(self):
        self.assertEqual(text_bytes("đ"),"đ".encode("utf-8"))
        for value in ("","đ"*32769,chr(0xD800),None):
            with self.assertRaises(ResultDenied):
                text_bytes(value)
