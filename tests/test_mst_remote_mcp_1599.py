import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, read_result


class EarlyReadRequestIdTests(unittest.TestCase):
    def test_invalid_id_before_provider_or_response_work(self):
        for request_id in (True, 0, 2**31):
            intent = ReadCallIntent("SSI", "https://mcp.ssi.com.vn/mcp", request_id, b"", ())
            with patch("scripts.mst_remote_mcp_runtime1189.remote_provider") as provider, patch("scripts.mst_remote_mcp_runtime1189.rpc_result") as response:
                with self.assertRaisesRegex(RuntimeDenied, "REQUEST_ID_DENIED"):
                    read_result(intent, b"{}")
                provider.assert_not_called()
                response.assert_not_called()
