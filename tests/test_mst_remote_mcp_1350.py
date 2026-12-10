import unittest

from scripts.mst_remote_mcp_dnse1229 import dnse_refresh_guard, QualificationDenied
from test_mst_remote_mcp_1233 import qualified
from test_mst_remote_mcp_1237 import lease


class DnseRefreshLeaseConsumptionTests(unittest.TestCase):
    def test_invalid_mutated_lease_denied_before_guard_construction(self):
        l = lease()
        object.__setattr__(l.secrets, "access_token", "invalid\n")
        with self.assertRaises(QualificationDenied):
            dnse_refresh_guard(qualified(), l)
