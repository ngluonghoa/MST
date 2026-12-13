import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, TokenLease, SecretTokens, bearer_value
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class DirectPolicyClientTests(unittest.TestCase):
    def test_client_mutation_and_subclass_denied_at_construction(self):
        c = fixture_client()
        class Alias(type(c)):
            pass
        with self.assertRaisesRegex(TokenDenied, "POLICY_INVALID"):
            TokenPolicy(Alias(**vars(c)), "market.read", False)
        object.__setattr__(c, "client_id", "")
        with self.assertRaisesRegex(TokenDenied, "POLICY_INVALID"):
            TokenPolicy(c, "market.read", False)
        self.assertEqual(TokenPolicy(fixture_client(), "market.read", False).requested_scopes, "market.read")
