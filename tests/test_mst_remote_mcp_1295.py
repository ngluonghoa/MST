import unittest
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease
from test_mst_remote_mcp_1255 import init_reply

class InitializeWireTests(unittest.TestCase):
    def test_mutated_pending_initialize_held(self):
        g=ObservedRuntime(lease(),NOW)
        p=g.begin_initialize(1,NOW)
        object.__setattr__(p.request,"body",b'{"changed":1}')
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_initialize(p,init_reply(),NOW)
        self.assertEqual(g.status()["phase"],"HELD")
        self.assertIsNone(g._phase_wire)
        self.assertIsNone(g._value)
        h=ObservedRuntime(lease(),NOW)
        q=h.begin_initialize(1,NOW)
        h.complete_initialize(q,init_reply(),NOW)
        self.assertIsNone(h._phase_wire)
