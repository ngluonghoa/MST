import unittest
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, require_token_policy, validated_expiry
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class MissingTokenLifetimePolicyTests(unittest.TestCase):
    def test_missing_explicit_limit_cannot_restore_default(self):
        policy = TokenPolicy(fixture_client(), "market.read", False, 30)
        self.assertIs(require_token_policy(policy), policy)
        with self.assertRaisesRegex(TokenDenied, "TOKEN_EXPIRY_DENIED"):
            validated_expiry({"expires_in": 60}, policy, NOW)
        object.__delattr__(policy, "max_access_seconds")
        with self.assertRaisesRegex(TokenDenied, "POLICY_INVALID"):
            validated_expiry({"expires_in": 60}, policy, NOW)
