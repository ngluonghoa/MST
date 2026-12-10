import unittest
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1249 import token_policy
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import callback

class AuthorizationSessionBindingTests(unittest.TestCase):
    def test_coherent_state_and_authorization_url_drift_held(self):
        a = observed_authorization(token_policy(), NOW)
        g = ObservedCodeGuard(a, NOW)
        state = "A" * 43 if a.session.state != "A" * 43 else "B" * 43
        object.__setattr__(a.session, "state", state)
        object.__setattr__(a, "url", scoped_authorization_url(a.policy.policy, a.session, NOW))
        require_authorization(a, NOW)
        with self.assertRaisesRegex(ObservedDenied, "OBSERVED_AUTHORIZATION_DRIFT"):
            g.begin(callback(a), NOW)
        with self.assertRaisesRegex(ObservedDenied, "OBSERVED_CODE_HOLD"):
            g.begin(callback(a), NOW)
