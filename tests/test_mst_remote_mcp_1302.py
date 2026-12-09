import unittest
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1259 import reviewed
from test_mst_remote_mcp_1261 import reply

class PostReadReviewBindingTests(unittest.TestCase):
    def test_post_dispatch_review_drift_terminal_and_valid_receipt(self):
        g,r=reviewed()
        p=g.begin_read(r,{"symbol":"FIXTURE"},NOW)
        object.__setattr__(r.rules[0],"allowed",("OTHER",))
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_read(p,reply(),NOW)
        self.assertEqual(g.status()["phase"],"HELD")
        self.assertIsNone(g._review_pin)
        h,t=reviewed()
        q=h.begin_read(t,{"symbol":"FIXTURE"},NOW)
        _,receipt=h.complete_read(q,reply(),NOW)
        self.assertIs(receipt["review_binding_verified"],True)
        self.assertFalse(receipt["source_qualified"])
        self.assertIsNone(h._review_pin)
