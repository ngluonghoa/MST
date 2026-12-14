import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_token1179 import TokenDenied, require_token_lease
from test_mst_remote_mcp_1184 import fixture_lease


class DetachedScopeCardinalityTests(unittest.TestCase):
    def test_bounded_constructor_and_revalidation(self):
        lease = fixture_lease()
        self.assertIs(require_token_lease(lease), lease)
        scopes = frozenset("fixture."+str(i) for i in range(4096))
        with self.assertRaisesRegex(TokenDenied, "TOKEN_SCOPE_MISMATCH"):
            replace(lease, scopes=scopes)
        object.__setattr__(lease, "scopes", scopes)
        with self.assertRaisesRegex(TokenDenied, "LEASE_INVALID"):
            require_token_lease(lease)
