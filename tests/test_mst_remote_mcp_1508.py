import unittest
from scripts.mst_remote_mcp_runtime1189 import ToolInventory, RuntimeDenied, require_inventory

class TerminalInventoryTests(unittest.TestCase):
    def test_terminal_page_must_be_complete(self):
        valid=ToolInventory(cursors=("a","b","c","d"),pages=5,complete=True)
        self.assertIs(require_inventory(valid),valid)
        invalid=ToolInventory(cursors=("a","b","c","d","e"),pages=5)
        with self.assertRaisesRegex(RuntimeDenied,"INVENTORY_STATE_INVALID"):
            require_inventory(invalid)
