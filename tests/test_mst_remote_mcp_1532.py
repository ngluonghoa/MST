import unittest
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, encode_message, read_result

class ReadIntentBodyBudgetTests(unittest.TestCase):
    def test_detached_body_limit(self):
        body=encode_message({"jsonrpc":"2.0","id":3,"result":{"structuredContent":{}}})
        def intent(size):
            return ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"x"*size,())
        self.assertEqual(read_result(intent(65536),body)[0],{})
        with self.assertRaisesRegex(RuntimeDenied,"READ_INTENT_REQUIRED"):
            read_result(intent(65537),body)
