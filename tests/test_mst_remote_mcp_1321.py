import unittest
from datetime import timedelta

from scripts.mst_remote_mcp_http1219 import InventoryGuard, HttpDenied
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW
from test_mst_remote_mcp_1228 import ready, listing


class StandaloneInventoryClockTests(unittest.TestCase):
    def test_response_cannot_predate_page_request(self):
        g = InventoryGuard(ready(fixture_lease()))
        p = g.begin(NOW + timedelta(seconds=3))
        with self.assertRaisesRegex(HttpDenied, "HTTP_INVENTORY_CLOCK_ROLLBACK"):
            g.complete(p, listing(), NOW + timedelta(seconds=2))
        self.assertTrue(g._held)
        self.assertIsNone(g._last_now)

    def test_next_page_cannot_predate_previous_response(self):
        g = InventoryGuard(ready(fixture_lease()))
        p = g.begin(NOW + timedelta(seconds=1))
        g.complete(p, listing(cursor="next"), NOW + timedelta(seconds=3))
        with self.assertRaisesRegex(HttpDenied, "HTTP_INVENTORY_CLOCK_ROLLBACK"):
            g.begin(NOW + timedelta(seconds=2))
        self.assertTrue(g._held)
