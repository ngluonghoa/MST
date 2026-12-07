import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, initialize_request, initialize_result, encode_message, decode_message

def init_reply(version="2025-11-25",caps=None):
    return encode_message({"jsonrpc":"2.0","id":1,"result":{"protocolVersion":version,"capabilities":caps if caps is not None else {"tools":{}},"serverInfo":{"name":"fixture","version":"1"}}})

class InitializeTests(unittest.TestCase):
    def test_version_pin(self):
        v="2025-11-25"
        self.assertEqual(decode_message(initialize_request(1,v))["params"]["protocolVersion"],v)
        self.assertTrue(initialize_result(init_reply(),1,v).tools_supported)
        with self.assertRaises(RuntimeDenied):initialize_result(init_reply("2025-06-18"),1,v)
        with self.assertRaises(RuntimeDenied):initialize_request(1,"2026-07-28")
        with self.assertRaises(RuntimeDenied):initialize_result(init_reply(caps={"tools":{"listChanged":1}}),1,v)

