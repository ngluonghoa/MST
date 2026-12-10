import unittest

from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, extract_tokens, validated_expiry, validated_scopes
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class TokenResponsePolicyConsumptionTests(unittest.TestCase):
    def test_mutated_refresh_policy_cannot_accept_tokens(self):
        policy = TokenPolicy(fixture_client(), "market.read", False)
        object.__setattr__(policy, "allow_refresh", 1)
        body = {"token_type": "Bearer", "access_token": "fake-access", "refresh_token": "fake-refresh",
                "scope": "market.read", "expires_in": 60}
        with self.assertRaises(TokenDenied):
            extract_tokens(body, policy)
        with self.assertRaises(TokenDenied):
            validated_expiry(body, policy, NOW)
        with self.assertRaises(TokenDenied):
            validated_scopes(body, policy)
