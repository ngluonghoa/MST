import unittest

from scripts.mst_remote_mcp_observed1244 import require_observed_lease, ObservedDenied
from test_mst_remote_mcp_1251 import lease


class ObservedLeaseConsumptionTests(unittest.TestCase):
    def test_invalid_mutated_secret_denied_before_lease_consumption(self):
        value = lease()
        object.__setattr__(value.lease.secrets, "access_token", "bad\n")
        with self.assertRaises(ObservedDenied):
            require_observed_lease(value)
        good = lease()
        self.assertIs(require_observed_lease(good), good)
