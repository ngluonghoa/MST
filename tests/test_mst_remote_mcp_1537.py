import unittest
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, encode_message, read_result

class ReadHeaderAggregateBudgetTests(unittest.TestCase):
    def test_exact_header_text_budget(self):
        headers=tuple((f"X{i:02d}","a"*4093) for i in range(16))
        def intent(rows):
            return ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",rows)
        body=encode_message({"jsonrpc":"2.0","id":3,"result":{"structuredContent":{}}})
        self.assertEqual(read_result(intent(headers),body)[0],{})
        with self.assertRaisesRegex(RuntimeDenied,"READ_INTENT_REQUIRED"):
            read_result(intent(headers+(("Y",""),)),body)
