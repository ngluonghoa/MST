import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_runtime1189 import (ToolInventory, ListedTool, RuntimeDenied,
    append_page, list_request, require_reviewed_tool, LegacySession, LegacyCapabilities)
from test_mst_remote_mcp_1195 import reviewed_fixture
from test_mst_remote_mcp_1193 import tools_reply


class InventoryConsumptionTests(unittest.TestCase):
    def test_incoherent_page_history_is_not_a_valid_cursor(self):
        s = LegacySession(LegacyCapabilities("2025-11-25", True, False))
        for inventory in (ToolInventory(pages=True), ToolInventory(cursors=("x",), pages=0),
                          ToolInventory(cursors=("x", "x"), pages=2),
                          ToolInventory(cursors=("bad\n",), pages=1)):
            with self.assertRaises(RuntimeDenied):
                list_request(s, 2, inventory)
            with self.assertRaises(RuntimeDenied):
                append_page(inventory, tools_reply([]), 2)

    def test_fabricated_inventory_cannot_qualify_review(self):
        review, inventory = reviewed_fixture()
        for broken in (replace(inventory, pages=0),
                       replace(inventory, tools=inventory.tools + inventory.tools),
                       replace(inventory, tools=(ListedTool(review.name, "invalid"),))):
            with self.assertRaises(RuntimeDenied):
                require_reviewed_tool(review, "SSI", broken)
        require_reviewed_tool(review, "SSI", inventory)
