import unittest
from scripts.mst_remote_mcp_runtime1189 import (
    RuntimeDenied, LegacyCapabilities, LegacySession, ToolInventory,
    ArgumentRule, ReadCallIntent, encode_message, decode_message, append_page, read_result,
)
from test_mst_remote_mcp_1193 import tools_reply

class WireExpansionBudgetTests(unittest.TestCase):
    def test_shared_subtrees_cannot_expand_without_bound(self):
        value = [0]
        for _ in range(17):
            value = [value, value]
        with self.assertRaisesRegex(RuntimeDenied, "MESSAGE_INVALID"):
            encode_message({"x": value})
        shared = [1,2]
        self.assertEqual(decode_message(encode_message({"x": [shared, shared]})), {"x": [[1,2],[1,2]]})
