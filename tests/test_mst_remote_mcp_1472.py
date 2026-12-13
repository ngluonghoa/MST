import unittest
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, encode_message, read_result

class DetachedHeaderNamesTests(unittest.TestCase):
    def test_invalid_or_duplicate_names(self):
        body = encode_message({"jsonrpc":"2.0","id":3,"result":{"structuredContent":{}}})
        for headers in ((("bad name","x"),), (("","x"),), (("X","a"),("x","b"))):
            with self.assertRaisesRegex(RuntimeDenied, "READ_INTENT_REQUIRED"):
                read_result(ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",headers), body)
        self.assertEqual(read_result(ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",(("X","a"),)), body)[0], {})
