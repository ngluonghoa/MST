import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, rpc_request, decode_message


class MethodLookupBudgetTests(unittest.TestCase):
    def test_long_method_never_reaches_registry(self):
        for name in ("initialize", "tools/list", "tools/call"):
            self.assertEqual(decode_message(rpc_request(1, name, {}))["method"], name)
        class Registry:
            def __contains__(self, value):
                raise AssertionError("unbounded lookup")
        with patch("scripts.mst_remote_mcp_runtime1189._METHODS", Registry()):
            with self.assertRaisesRegex(RuntimeDenied, "METHOD_DENIED"):
                rpc_request(1, "x" * 65537, {})
