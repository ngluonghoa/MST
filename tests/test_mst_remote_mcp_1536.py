import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, encode_message, read_result

class ReadHeaderEarlyNameQualificationTests(unittest.TestCase):
    def test_oversized_name_rejected_before_response_consumption(self):
        intent=ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",(("X"*65537,"v"),))
        with patch("scripts.mst_remote_mcp_runtime1189.rpc_result") as result:
            with self.assertRaisesRegex(RuntimeDenied,"READ_INTENT_REQUIRED"):
                read_result(intent,b"{}")
            result.assert_not_called()
        body=encode_message({"jsonrpc":"2.0","id":3,"result":{"structuredContent":{}}})
        self.assertEqual(read_result(ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",(("X"*64,"v"),)),body)[0],{})

    def test_invalid_large_name_does_not_allocate_lowercase_copy(self):
        import tracemalloc
        intent=ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",3,b"",(("X"*(4*1024*1024),"v"),))
        self.assertFalse(tracemalloc.is_tracing())
        tracemalloc.start()
        try:
            with self.assertRaisesRegex(RuntimeDenied,"READ_INTENT_REQUIRED"):
                read_result(intent,b"{}")
            _, peak=tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        self.assertLess(peak,2*1024*1024)
