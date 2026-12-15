import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_observed1244 import ObservedRefreshGuard, ObservedDenied
from test_mst_remote_mcp_1251 import lease
from test_mst_remote_mcp_1250 import NOW


class RefreshPreparationDisposalTests(unittest.TestCase):
    def test_failed_underlying_begin_drops_wrapper_lease(self):
        guard = ObservedRefreshGuard(lease("DNSE", True))
        with patch.object(guard._guard, "begin", side_effect=ValueError("fixture")):
            with self.assertRaises(ValueError):
                guard.begin(NOW)
        self.assertIsNone(guard._guard)
        self.assertIsNone(guard._value)
        with self.assertRaisesRegex(ObservedDenied, "OBSERVED_REFRESH_HOLD"):
            guard.begin(NOW)
