import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, read_result


class StandaloneReadIntentIdentityTests(unittest.TestCase):
    def test_forged_resource_or_provider_and_mutable_wire_denied(self):
        intent = ReadCallIntent("SSI", "https://mcp.ssi.com.vn/mcp", 1, b"fixture", ())
        body = b'{"jsonrpc":"2.0","id":1,"result":{"structuredContent":{"fixture":1}}}'
        for bad in (replace(intent, resource="https://example.invalid/mcp"),
                    replace(intent, provider="OTHER"), replace(intent, body=bytearray(intent.body))):
            with self.assertRaises(RuntimeDenied):
                read_result(bad, body)
        data, receipt = read_result(intent, body)
        self.assertEqual(data, {"fixture": 1})
        self.assertIs(receipt["transport_verified"], False)
