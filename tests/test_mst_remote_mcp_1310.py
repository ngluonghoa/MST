import unittest
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease, body

class RefreshLeaseBindingTests(unittest.TestCase):
    def test_mutated_rotated_lease_cannot_start_another_refresh(self):
        g = ObservedRefreshGuard(lease("DNSE", True))
        p = g.begin(NOW)
        n = g.complete(p, body(True, "new-access", "new-refresh"), NOW)
        self.assertEqual(n.lease.generation, 1)
        object.__setattr__(n.lease.secrets, "refresh_token", "changed-refresh")
        with self.assertRaisesRegex(ObservedDenied, "OBSERVED_REFRESH_LEASE_DRIFT"):
            g.begin(NOW)
        self.assertIsNone(g._value)
        with self.assertRaises(ObservedDenied):
            g.begin(NOW)
