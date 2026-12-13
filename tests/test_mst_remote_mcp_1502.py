import unittest
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, encode_message, read_result

class DetachedResultVocabularyTests(unittest.TestCase):
    def test_unsupported_result_field_denied(self):
        intent=ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",())
        def body(result):
            return encode_message({"jsonrpc":"2.0","id":3,"result":result})
        self.assertEqual(read_result(intent,body({"structuredContent":{}}))[0],{})
        with self.assertRaisesRegex(RuntimeDenied,"TOOL_RESULT_DENIED"):
            read_result(intent,body({"structuredContent":{},"unsupported":True}))
