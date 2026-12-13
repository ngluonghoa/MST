import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, ToolInventory, append_page
from test_mst_remote_mcp_1193 import tools_reply


class StandaloneCursorIdentityTests(unittest.TestCase):
    def test_coercive_cursor_cannot_satisfy_page_correlation(self):
        class CursorAlias(str):
            pass

        class AlwaysEqual:
            def __eq__(self, other):
                return True

            def __ne__(self, other):
                return False

        initial = ToolInventory()
        with self.assertRaisesRegex(RuntimeDenied, "INVENTORY_CURSOR_MISMATCH"):
            append_page(initial, tools_reply([]), 2, AlwaysEqual())
        page = append_page(initial, tools_reply([], "next"), 2)
        with self.assertRaisesRegex(RuntimeDenied, "INVENTORY_CURSOR_MISMATCH"):
            append_page(page, tools_reply([]), 3, CursorAlias("next"))
        self.assertTrue(append_page(page, tools_reply([]), 3, "next").complete)
