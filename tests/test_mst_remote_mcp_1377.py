import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, ToolInventory, append_page, encode_message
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
        second_reply = encode_message({"jsonrpc": "2.0", "id": 3, "result": {"tools": [], "nextCursor": None}})
        with self.assertRaisesRegex(RuntimeDenied, "INVENTORY_CURSOR_MISMATCH"):
            append_page(page, second_reply, 3, CursorAlias("next"))
        with self.assertRaisesRegex(RuntimeDenied, "RESPONSE_ID_MISMATCH"):
            append_page(page, tools_reply([]), 3, "next")
        self.assertTrue(append_page(page, second_reply, 3, "next").complete)
