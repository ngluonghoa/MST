import unittest
from scripts.mst_remote_mcp_runtime1189 import (
    RuntimeDenied, LegacyCapabilities, LegacySession, ToolInventory,
    ArgumentRule, ReadCallIntent, encode_message, decode_message, append_page, read_result,
)
from test_mst_remote_mcp_1193 import tools_reply

class InventoryFinalPageTests(unittest.TestCase):
    def test_fifth_page_must_be_terminal(self):
        i = ToolInventory()
        for n in range(4):
            i = append_page(i, tools_reply([], str(n)), 2, str(n-1) if n else None)
        with self.assertRaisesRegex(RuntimeDenied, "INVENTORY_PAGE_LIMIT"):
            append_page(i, tools_reply([], "4"), 2, "3")
        self.assertTrue(append_page(i, tools_reply([]), 2, "3").complete)
