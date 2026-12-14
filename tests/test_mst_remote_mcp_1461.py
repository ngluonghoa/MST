import unittest
from scripts.mst_remote_mcp_runtime1189 import (
    RuntimeDenied, LegacyCapabilities, LegacySession, ToolInventory,
    ArgumentRule, ReadCallIntent, encode_message, decode_message, append_page, read_result,
)
from test_mst_remote_mcp_1193 import tools_reply

class WireDepthBudgetTests(unittest.TestCase):
    def test_deep_or_recursive_containers_denied(self):
        value = None
        for _ in range(65):
            value = [value]
        with self.assertRaisesRegex(RuntimeDenied, "MESSAGE_INVALID"):
            encode_message({"x": value})
        cycle = []
        cycle.append(cycle)
        with self.assertRaisesRegex(RuntimeDenied, "MESSAGE_INVALID"):
            encode_message({"x": cycle})
        self.assertEqual(decode_message(encode_message({"x": [[1]]})), {"x": [[1]]})
