import unittest
from scripts.mst_remote_mcp_http1219 import InventoryGuard
from test_mst_remote_mcp_1228 import ready, listing
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW


class InventoryHoldDisposalTests(unittest.TestCase):
    def test_hold_releases_bound_lease(self):
        for abandon in (True, False):
            guard = InventoryGuard(ready(fixture_lease()))
            pending = guard.begin(NOW)
            if abandon:
                guard.abandon_ambiguous(pending)
            else:
                with self.assertRaises(ValueError):
                    guard.complete(pending, listing(3), NOW)
            self.assertIsNone(guard._bound)
            self.assertIsNone(guard._pin)
