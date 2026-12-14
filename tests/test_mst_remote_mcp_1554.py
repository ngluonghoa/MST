import unittest
from scripts.mst_remote_mcp_runtime1189 import ListedTool, RuntimeDenied, ToolInventory, require_inventory


class IncompleteListedToolTests(unittest.TestCase):
    def test_missing_schema_is_denied(self):
        tool = ListedTool("fixture.read", "a"*64)
        self.assertEqual(require_inventory(ToolInventory((tool,), (), 1, True)).tools, (tool,))
        object.__delattr__(tool, "schema_sha256")
        with self.assertRaisesRegex(RuntimeDenied, "INVENTORY_TOOL_INVALID"):
            require_inventory(ToolInventory((tool,), (), 1, True))
