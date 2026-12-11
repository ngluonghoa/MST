import unittest

from scripts.mst_remote_mcp_runtime1189 import rpc_request, RuntimeDenied, decode_message


class RpcRequestTypeTests(unittest.TestCase):
    def test_equal_subclass_method_and_parameter_mapping_denied(self):
        class Text(str):
            pass

        class Mapping(dict):
            pass

        for method, params in ((Text("tools/list"), {}), ("tools/list", Mapping())):
            with self.assertRaises(RuntimeDenied):
                rpc_request(1, method, params)
        self.assertEqual(decode_message(rpc_request(1, "tools/list", {}))["method"], "tools/list")
