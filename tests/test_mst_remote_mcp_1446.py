import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, TokenLease, SecretTokens, bearer_value
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class DirectLeaseValueTests(unittest.TestCase):
    def test_mutated_nested_fields_denied(self):
        lease = fixture_lease()
        object.__setattr__(lease.secrets, "access_token", "bad token")
        with self.assertRaisesRegex(TokenDenied, "TOKEN_VALUE_INVALID"):
            replace(lease)
        lease = fixture_lease()
        object.__setattr__(lease.policy, "max_access_seconds", True)
        with self.assertRaisesRegex(TokenDenied, "POLICY_INVALID"):
            replace(lease)
