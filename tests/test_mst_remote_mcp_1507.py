import unittest
from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, encode_message, decode_message

class RpcTextBudgetTests(unittest.TestCase):
    def test_cumulative_text_bound(self):
        self.assertEqual(decode_message(encode_message({"a":["b"]})),{"a":["b"]})
        for value in ({"x": "a"*65536}, {"x"*65537: 1}, {"a": ["x"*33000]*2}):
            with self.assertRaisesRegex(RuntimeDenied, "MESSAGE_INVALID"):
                encode_message(value)
