import unittest
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1255 import initialized
from test_mst_remote_mcp_1256 import ready

class ObservedRuntimeListIntentTests(unittest.TestCase):
    def test_only_after_ack_and_single_pending(self):
        with self.assertRaises(ObservedRuntimeDenied):
            initialized().begin_list(NOW)
        g=ready()
        p=g.begin_list(NOW)
        self.assertEqual(p.request_id,2)
        self.assertEqual(dict(p.request.headers)["Mcp-Session-Id"],"fixture-session")
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_list(NOW)
