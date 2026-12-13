import unittest

from scripts.mst_remote_mcp_http1219 import HttpDenied, InventoryGuard
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1228 import ready
from test_mst_remote_mcp_1173 import NOW


class InventoryGuardConstructionTests(unittest.TestCase):
    def test_invalid_bound_session_cannot_create_inventory_guard(self):
        for field, value in (("ready", 1), ("last_id", True), ("lease", None)):
            bound = ready(fixture_lease())
            object.__setattr__(bound, field, value)
            with self.assertRaises(HttpDenied):
                InventoryGuard(bound)
        self.assertEqual(InventoryGuard(ready(fixture_lease())).begin(NOW).request_id, 2)
