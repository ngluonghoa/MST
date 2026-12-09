import unittest
from datetime import timedelta
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease, body

class RefreshClockBindingTests(unittest.TestCase):
    def test_rollback_after_begin_or_successful_rotation_holds(self):
        for finish in (False, True):
            g = ObservedRefreshGuard(lease("DNSE", True))
            p = g.begin(NOW + timedelta(seconds=2))
            if finish:
                g.complete(p, body(True, "new-access", "new-refresh"), NOW + timedelta(seconds=3))
                with self.assertRaisesRegex(ObservedDenied, "OBSERVED_REFRESH_CLOCK_ROLLBACK"):
                    g.begin(NOW + timedelta(seconds=1))
            else:
                with self.assertRaisesRegex(ObservedDenied, "OBSERVED_REFRESH_CLOCK_ROLLBACK"):
                    g.complete(p, body(True, "new-access", "new-refresh"), NOW + timedelta(seconds=1))
            self.assertIsNone(g._last_now)
            with self.assertRaises(ObservedDenied):
                g.begin(NOW + timedelta(seconds=4))
