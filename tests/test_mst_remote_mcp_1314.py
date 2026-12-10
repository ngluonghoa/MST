import unittest

from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1256 import ready
from test_mst_remote_mcp_1258 import listing


class RuntimeBoundSessionPinTests(unittest.TestCase):
    def test_retained_page_handle_cannot_retarget_next_request(self):
        for field, value in (("session_id", "other-session"),):
            g = ready()
            p = g.begin_list(NOW)
            g.complete_list(p, listing(cursor="next"), NOW)
            object.__setattr__(p.bound.session, field, value)
            with self.assertRaises(ObservedRuntimeDenied):
                g.begin_list(NOW)
            self.assertEqual(g.status()["phase"], "HELD")
            self.assertIsNone(g._bound_pin)

    def test_retained_page_handle_cannot_change_negotiated_capabilities(self):
        for field, value in (("tools_supported", False), ("list_changed", True),
                             ("version", "2025-06-18")):
            g = ready()
            p = g.begin_list(NOW)
            object.__setattr__(p.bound.session.capabilities, field, value)
            with self.assertRaises(ObservedRuntimeDenied):
                g.complete_list(p, listing(), NOW)
            self.assertEqual(g.status()["phase"], "HELD")

    def test_unchanged_session_progresses_and_disposes_pin(self):
        g = ready()
        p = g.begin_list(NOW)
        g.complete_list(p, listing(cursor="next"), NOW)
        q = g.begin_list(NOW)
        self.assertEqual(dict(q.request.headers)["Mcp-Session-Id"], "fixture-session")
        self.assertEqual(q.request_id, 3)
        self.assertTrue(g.complete_list(q, listing(3, "fixture.other"), NOW).complete)
        g.close()
        self.assertIsNone(g._bound_pin)
