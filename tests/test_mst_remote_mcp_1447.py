import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, TokenLease, SecretTokens, bearer_value
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class DirectLeaseScopeTests(unittest.TestCase):
    def test_equal_nonexact_scope_container_and_member_denied(self):
        class Scope(str):
            pass
        class ScopeSet(frozenset):
            pass
        lease = fixture_lease()
        for scopes in (ScopeSet({"market.read"}), frozenset({Scope("market.read")})):
            with self.assertRaisesRegex(TokenDenied, "TOKEN_SCOPE_MISMATCH"):
                replace(lease, scopes=scopes)
        self.assertEqual(replace(lease, scopes=frozenset({"market.read"})), lease)
