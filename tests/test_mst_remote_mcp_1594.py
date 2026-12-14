import unittest
from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, ToolInventory, require_inventory


class ExplicitInventoryStateTests(unittest.TestCase):
    def test_each_missing_default_field_is_denied(self):
        for field in ("tools", "cursors", "pages", "complete"):
            inventory = ToolInventory()
            self.assertIs(require_inventory(inventory), inventory)
            object.__delattr__(inventory, field)
            with self.assertRaisesRegex(RuntimeDenied, "INVENTORY_STATE_INVALID"):
                require_inventory(inventory)
