import unittest
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1255 import initialized

class NotificationWireTests(unittest.TestCase):
    def test_notification_wire_drift_terminal(self):
        g=initialized()
        p=g.begin_notification(NOW)
        object.__setattr__(p,"headers",())
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_notification(p,ResponseEnvelope(202,(),b""),NOW)
        self.assertEqual(g.status()["phase"],"HELD")
        self.assertIsNone(g._phase_wire)
        h=initialized()
        q=h.begin_notification(NOW)
        h.complete_notification(q,ResponseEnvelope(202,(),b""),NOW)
        self.assertIsNone(h._phase_wire)
