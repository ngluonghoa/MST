import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, ReadCallIntent, read_result, encode_message

class ReadResultTests(unittest.TestCase):
    def test_metadata_only_and_errors(self):
        i=ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",())
        def body(result):return encode_message({"jsonrpc":"2.0","id":3,"result":result})
        data,r=read_result(i,body({"structuredContent":{"fictional":"payload"}}))
        self.assertEqual(data,{"fictional":"payload"})
        self.assertNotIn("payload",repr(r))
        self.assertFalse(r["source_qualified"])
        self.assertFalse(r["trading_authorized"])
        for v in ({"structuredContent":{},"isError":True},{"structuredContent":{},"isError":1},{"content":[{"text":"fictional"}]}):
            with self.assertRaises(RuntimeDenied):read_result(i,body(v))

