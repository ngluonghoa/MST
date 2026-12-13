import unittest

from scripts.mst_remote_mcp_oauth1169 import CallbackCode, new_session
from scripts.mst_remote_mcp_token1179 import TokenPolicy, TokenDenied, scoped_authorization_url, scoped_code_exchange
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class ScopedPolicyConsumptionTests(unittest.TestCase):
    def test_mutated_policy_denied_before_url_or_exchange(self):
        for field, value in (("requested_scopes", ""), ("allow_refresh", 1), ("max_access_seconds", 0)):
            policy = TokenPolicy(fixture_client(), "market.read", False)
            session = new_session(policy.client, NOW)
            result = CallbackCode(session, "fake-code")
            object.__setattr__(policy, field, value)
            with self.assertRaises(TokenDenied):
                scoped_authorization_url(policy, session, NOW)
            with self.assertRaises(TokenDenied):
                scoped_code_exchange(policy, result, NOW)
