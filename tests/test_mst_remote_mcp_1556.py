import unittest
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, encode_message, read_result


class IncompleteReadIntentTests(unittest.TestCase):
    def test_missing_fields_denied(self):
        body = encode_message({"jsonrpc":"2.0","id":3,"result":{"structuredContent":{}}})
        for field in ("provider", "resource", "body", "headers", "request_id"):
            intent = ReadCallIntent("SSI", "https://mcp.ssi.com.vn/mcp", 3, b"", ())
            self.assertEqual(read_result(intent, body)[0], {})
            object.__delattr__(intent, field)
            with self.assertRaisesRegex(RuntimeDenied, "READ_INTENT_REQUIRED"):
                read_result(intent, body)
