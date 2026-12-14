import unittest
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, encode_message, read_result

class DetachedContainerTests(unittest.TestCase):
    def test_optional_container_shapes(self):
        i=ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",())
        def body(result):
            return encode_message({"jsonrpc":"2.0","id":3,"result":result})
        self.assertEqual(read_result(i,body({"structuredContent":{},"content":[],"_meta":{}}))[0],{})
        for bad in ({"content":None},{"content":{}},{"_meta":[]},{"_meta":False}):
            with self.assertRaisesRegex(RuntimeDenied,"TOOL_RESULT_DENIED"):
                read_result(i,body({"structuredContent":{},**bad}))
