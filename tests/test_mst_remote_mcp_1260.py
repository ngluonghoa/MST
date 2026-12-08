import unittest
from dataclasses import replace
from unittest.mock import patch
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1259 import reviewed

class ObservedRuntimeReadIntentTests(unittest.TestCase):
    def test_review_identity_args_and_rpc_sequence(self):
        g,r=reviewed()
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_read(replace(r),{"symbol":"FIXTURE"},NOW)
        with self.assertRaises(ValueError):
            g.begin_read(r,{"symbol":"OTHER"},NOW)
        with patch("http.client.HTTPSConnection") as net:
            p=g.begin_read(r,{"symbol":"FIXTURE"},NOW)
            self.assertEqual(p.request_id,3)
            self.assertEqual(p.resource,"https://ai.vcbs.com.vn/api/mcp")
            self.assertEqual(dict(p.headers)["Mcp-Session-Id"],"fixture-session")
            net.assert_not_called()
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_read(r,{"symbol":"FIXTURE"},NOW)
