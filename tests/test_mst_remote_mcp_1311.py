import unittest
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease, body

class RefreshIntentBindingTests(unittest.TestCase):
    def test_changed_request_is_held_and_original_handle_not_reusable(self):
        g = ObservedRefreshGuard(lease("DNSE", True))
        p = g.begin(NOW)
        object.__setattr__(p, "body", p.body + b"&scope=changed")
        with self.assertRaisesRegex(ObservedDenied, "OBSERVED_REFRESH_INTENT_DRIFT"):
            g.complete(p, body(True, "new-access", "new-refresh"), NOW)
        self.assertIsNone(g._intent_pin)
        with self.assertRaises(ObservedDenied):
            g.complete(p, body(True, "new-access", "new-refresh"), NOW)
