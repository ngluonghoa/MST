import unittest
from datetime import timedelta
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease
from test_mst_remote_mcp_1255 import init_reply
from test_mst_remote_mcp_1259 import reviewed
from test_mst_remote_mcp_1261 import reply

class ObservedRuntimeDisposalTests(unittest.TestCase):
    def test_close_and_fixed_status_without_secrets(self):
        g=ObservedRuntime(lease(),NOW)
        p=g.begin_initialize(1,NOW)
        self.assertTrue(g.status()["pending"])
        g.close()
        g.close()
        self.assertEqual(g.status()["phase"],"CLOSED")
        self.assertFalse(g.status()["pending"])
        self.assertIsNone(g._value)
        self.assertIsNone(g._pending)
        self.assertNotIn("fictional",str(g.status()))
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_initialize(p,init_reply(),NOW)
        h,r=reviewed()
        q=h.begin_read(r,{"symbol":"FIXTURE"},NOW)
        h.complete_read(q,reply(),NOW)
        self.assertEqual(h.status()["phase"],"RESULT")
        self.assertIsNone(h._value)
        self.assertIsNone(h._bound)
        self.assertIsNone(h._review)

    def test_expired_pending_lease_terminal(self):
        g=ObservedRuntime(lease(),NOW)
        p=g.begin_initialize(1,NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_initialize(p,init_reply(),NOW+timedelta(seconds=120))
        self.assertEqual(g.status()["phase"],"HELD")
        self.assertIsNone(g._value)
        self.assertFalse(g.status()["pending"])
