import unittest
from scripts.mst_remote_mcp_runtime1189 import (
    RuntimeDenied, LegacyCapabilities, LegacySession, ToolInventory,
    ArgumentRule, ReadCallIntent, encode_message, decode_message, append_page, read_result,
)
from test_mst_remote_mcp_1193 import tools_reply

class DetachedReadHeaderShapeTests(unittest.TestCase):
    def test_invalid_header_rows_denied_before_result_consumption(self):
        body = encode_message({"jsonrpc":"2.0","id":3,"result":{"structuredContent":{}}})
        for headers in ((("X",),), (("X", 1),), (["X","value"],), (("X","value"),)*65):
            intent = ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",headers)
            with self.assertRaisesRegex(RuntimeDenied, "READ_INTENT_REQUIRED"):
                read_result(intent, body)
        intent = ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",())
        self.assertEqual(read_result(intent, body)[0], {})
