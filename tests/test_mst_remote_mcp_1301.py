import unittest
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1259 import reviewed

class PreReadReviewBindingTests(unittest.TestCase):
    def test_rule_and_review_identity_drift_terminal(self):
        g,r=reviewed()
        object.__setattr__(r.rules[0],"allowed",("OTHER",))
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_read(r,{"symbol":"OTHER"},NOW)
        self.assertEqual(g.status()["phase"],"HELD")
        self.assertIsNone(g._review_pin)
        h,t=reviewed()
        object.__setattr__(t,"inventory_sha256","0"*64)
        with self.assertRaises(ObservedRuntimeDenied):
            h.begin_read(t,{"symbol":"FIXTURE"},NOW)
        self.assertEqual(h.status()["phase"],"HELD")
