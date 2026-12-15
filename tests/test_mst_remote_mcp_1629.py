import unittest
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, read_result
class EmptyReadIntentTests(unittest.TestCase):
    def test_empty_request_is_not_intent(self):
        intent = ReadCallIntent("DNSE", "https://mcp.dnse.com.vn/mcp", 1, b"", ())
        with self.assertRaisesRegex(RuntimeDenied, "READ_INTENT_REQUIRED"):
            read_result(intent, b'{"jsonrpc":"2.0","id":1,"result":{"structuredContent":{}}}')
