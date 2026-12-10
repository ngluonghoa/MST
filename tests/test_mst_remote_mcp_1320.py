import unittest

from scripts.mst_remote_mcp_http1219 import InventoryGuard, HttpDenied, prepare_list
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW
from test_mst_remote_mcp_1228 import ready, listing


class StandaloneInventoryBindingTests(unittest.TestCase):
    def test_returned_cursor_and_session_are_pinned(self):
        for field in ("cursor", "session"):
            g = InventoryGuard(ready(fixture_lease()))
            p = g.begin(NOW)
            inv = g.complete(p, listing(cursor="next"), NOW)
            if field == "cursor":
                object.__setattr__(inv, "cursors", ("other",))
            else:
                object.__setattr__(p.bound.session, "session_id", "other-session")
            with self.assertRaises(HttpDenied):
                g.begin(NOW)
            self.assertTrue(g._held)

    def test_coherent_pending_wire_rewrite_cannot_pass(self):
        g = InventoryGuard(ready(fixture_lease()))
        p = g.begin(NOW)
        object.__setattr__(p.bound.session, "session_id", "other-session")
        object.__setattr__(p, "request", prepare_list(p.bound, p.inventory, p.request_id, NOW).request)
        with self.assertRaises(HttpDenied):
            g.complete(p, listing(), NOW)
        self.assertTrue(g._held)
