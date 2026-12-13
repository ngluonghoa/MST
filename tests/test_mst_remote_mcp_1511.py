import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_http1219 import InventoryGuard, HttpDenied
from test_mst_remote_mcp_1228 import ready
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class InventoryAtomicBeginTests(unittest.TestCase):
    def test_failed_pin_enters_terminal_hold(self):
        g=InventoryGuard(ready(fixture_lease()))
        original=g._snapshot
        def snapshot(v):
            if type(v) is tuple:
                return original(v)
            raise ValueError("fixture")
        with patch.object(g,"_snapshot",side_effect=snapshot):
            with self.assertRaisesRegex(ValueError,"fixture"):
                g.begin(NOW)
        self.assertIsNone(g._pending)
        self.assertIsNone(g._pending_pin)
        with self.assertRaisesRegex(HttpDenied,"HTTP_INVENTORY_HOLD"):
            g.begin(NOW)
        self.assertEqual(InventoryGuard(ready(fixture_lease())).begin(NOW).request_id,2)
