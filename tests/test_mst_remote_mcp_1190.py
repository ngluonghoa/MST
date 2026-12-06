import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, rpc_request, rpc_result, decode_message, encode_message

class RpcTests(unittest.TestCase):
    def test_correlation(self):
        self.assertEqual(decode_message(rpc_request(1,"tools/list",{}))["id"],1)
        self.assertEqual(rpc_result(b'{"jsonrpc":"2.0","id":1,"result":{}}',1),{})
        for bad in (True,0,-1):
            with self.assertRaises(RuntimeDenied):rpc_request(bad,"tools/list",{})
        with self.assertRaises(RuntimeDenied):rpc_request(1,"resources/write",{})
        for d in ({"id":True,"result":{}},{"id":2,"result":{}},{"id":1,"error":{"message":"secret"}},{"id":1,"result":{},"error":{}}):
            with self.assertRaises(RuntimeDenied):rpc_result(encode_message(dict(d,jsonrpc="2.0")),1)

