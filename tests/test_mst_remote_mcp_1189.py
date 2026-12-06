import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, encode_message, decode_message

class MessageTests(unittest.TestCase):
    def test_bounded(self):
        self.assertEqual(decode_message(encode_message({"jsonrpc":"2.0","id":1})),{"jsonrpc":"2.0","id":1})
        for v in ({"x":float("nan")},{"x":"a"*65536}):
            with self.assertRaises(RuntimeDenied):encode_message(v)
        with self.assertRaises(RuntimeDenied):decode_message(b'{"id":1,"id":2}')

