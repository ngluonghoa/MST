import unittest
from scripts.mst_remote_mcp_http1219 import InventoryGuard, HttpDenied
from test_mst_remote_mcp_1228 import ready, listing
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW


class InventoryCompletionDisposalTests(unittest.TestCase):
    def test_final_inventory_drops_session(self):
        guard = InventoryGuard(ready(fixture_lease()))
        inventory = guard.complete(guard.begin(NOW), listing(), NOW)
        self.assertTrue(inventory.complete)
        self.assertIsNone(guard._bound)
        self.assertIsNone(guard._pin)
        with self.assertRaisesRegex(HttpDenied, "HTTP_INVENTORY_HOLD"):
            guard.begin(NOW)
