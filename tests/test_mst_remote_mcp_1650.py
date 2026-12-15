import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_observed1244 import require_observed_lease, ObservedDenied
from test_mst_remote_mcp_1251 import lease

class IncompleteObservedLeaseTests(unittest.TestCase):
    def test_missing_fields_denied_early(self):
        for field in ("policy", "lease"):
            value = lease()
            object.__delattr__(value, field)
            with patch("scripts.mst_remote_mcp_observed1244.require_token_policy", side_effect=AssertionError("late denial")):
                with self.assertRaisesRegex(ObservedDenied, "OBSERVED_LEASE_DENIED"):
                    require_observed_lease(value)
