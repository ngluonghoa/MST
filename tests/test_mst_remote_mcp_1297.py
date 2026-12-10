import unittest
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1256 import ready
from test_mst_remote_mcp_1258 import listing

class ListWireTests(unittest.TestCase):
    def test_list_wire_drift_and_cursor_rebind(self):
        g=ready()
        p=g.begin_list(NOW)
        object.__setattr__(p.request,"body",b'{"changed":1}')
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_list(p,listing(),NOW)
        self.assertEqual(g.status()["phase"],"HELD")
        self.assertIsNone(g._phase_wire)
        h=ready()
        q=h.begin_list(NOW)
        h.complete_list(q,listing(cursor="next"),NOW)
        self.assertIsNone(h._phase_wire)
        r=h.begin_list(NOW)
        self.assertIn(b'"cursor":"next"',r.request.body)
        object.__setattr__(r,"request_id",4)
        with self.assertRaises(ObservedRuntimeDenied):
            h.complete_list(r,listing(4,"fixture.other"),NOW)
        self.assertEqual(h.status()["phase"],"HELD")
