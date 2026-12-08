import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1255 import initialized

def ready():
    g=initialized()
    p=g.begin_notification(NOW)
    g.complete_notification(p,ResponseEnvelope(202,(),b""),NOW)
    return g

class ObservedRuntimeNotificationTests(unittest.TestCase):
    def test_bound_acknowledgement(self):
        g=initialized()
        p=g.begin_notification(NOW)
        self.assertEqual(dict(p.headers)["Mcp-Session-Id"],"fixture-session")
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_notification(replace(p),ResponseEnvelope(202,(),b""),NOW)
        g.complete_notification(p,ResponseEnvelope(202,(),b""),NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_notification(NOW)

    def test_wrong_session_ack_terminal(self):
        g=initialized()
        p=g.begin_notification(NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_notification(p,ResponseEnvelope(202,(("Mcp-Session-Id","wrong"),),b""),NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_notification(NOW)
