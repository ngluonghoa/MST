import unittest

from scripts.mst_remote_mcp_observed1244 import require_token_policy, ObservedDenied
from test_mst_remote_mcp_1249 import token_policy


class ObservedTokenPolicyConsumptionTests(unittest.TestCase):
    def test_equal_integer_refresh_flag_denied(self):
        p = token_policy()
        object.__setattr__(p.policy, "allow_refresh", 0)
        with self.assertRaises(ObservedDenied):
            require_token_policy(p)
        good = token_policy()
        self.assertIs(require_token_policy(good), good)
