import unittest
from datetime import timedelta
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease
from test_mst_remote_mcp_1255 import init_reply

class SessionClockTests(unittest.TestCase):
    def test_rollback_while_lease_still_valid_holds(self):
        g=ObservedRuntime(lease(),NOW)
        p=g.begin_initialize(1,NOW+timedelta(seconds=2))
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_initialize(p,init_reply(),NOW+timedelta(seconds=1))
        self.assertEqual(g.status()["phase"],"HELD")
        self.assertIsNone(g._last_now)
        self.assertIsNone(g._phase_wire)
        h=ObservedRuntime(lease(),NOW)
        q=h.begin_initialize(1,NOW)
        h.complete_initialize(q,init_reply(),NOW)
        self.assertEqual(h.status()["phase"],"INITIALIZED")
        h.close()
        self.assertIsNone(h._last_now)
