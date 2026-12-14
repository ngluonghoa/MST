import unittest
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, encode_message, read_result

class DetachedHeaderValuesTests(unittest.TestCase):
    def test_invalid_value_wire_bounds(self):
        body = encode_message({"jsonrpc":"2.0","id":3,"result":{"structuredContent":{}}})
        for value in ("a\r\nb", "\x7f", "é", "x"*4097):
            with self.assertRaisesRegex(RuntimeDenied, "READ_INTENT_REQUIRED"):
                read_result(ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",(("X",value),)), body)
        self.assertEqual(read_result(ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",(("X",""),)), body)[0], {})
