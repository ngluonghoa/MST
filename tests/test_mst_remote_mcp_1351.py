import unittest

from scripts.mst_remote_mcp_binding1294 import BindingDenied, inventory_snapshot
from scripts.mst_remote_mcp_runtime1189 import ListedTool, ToolInventory


class InventorySnapshotValidationTests(unittest.TestCase):
    def test_invalid_cursor_chronology_and_tool_digest_denied(self):
        for i in (ToolInventory(cursors=("c",), pages=0),
                  ToolInventory(tools=(ListedTool("fixture", "invalid"),), pages=1, complete=True)):
            with self.assertRaises(BindingDenied):
                inventory_snapshot(i)
        self.assertEqual(inventory_snapshot(ToolInventory()), ((), (), 0, False))
