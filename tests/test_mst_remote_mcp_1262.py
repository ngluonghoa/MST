import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease
from test_mst_remote_mcp_1255 import initialized,init_reply
from test_mst_remote_mcp_1256 import ready
from test_mst_remote_mcp_1259 import reviewed

class ObservedRuntimeAmbiguityTests(unittest.TestCase):
    def test_all_pending_phases_terminal_and_exact_handle(self):
        g=ObservedRuntime(lease(),NOW)
        p=g.begin_initialize(1,NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.abandon_ambiguous(replace(p))
        g.abandon_ambiguous(p)
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_initialize(p,init_reply(),NOW)
        h=initialized()
        q=h.begin_notification(NOW)
        h.abandon_ambiguous(q)
        with self.assertRaises(ObservedRuntimeDenied):
            h.begin_notification(NOW)
        i=ready()
        a=i.begin_list(NOW)
        i.abandon_ambiguous(a)
        with self.assertRaises(ObservedRuntimeDenied):
            i.begin_list(NOW)
        j,r=reviewed()
        b=j.begin_read(r,{"symbol":"FIXTURE"},NOW)
        j.abandon_ambiguous(b)
        with self.assertRaises(ObservedRuntimeDenied):
            j.begin_read(r,{"symbol":"FIXTURE"},NOW)
