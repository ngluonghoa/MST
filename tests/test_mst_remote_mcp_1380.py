import unittest

from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, validated_scopes
from test_mst_remote_mcp_1170 import fixture_client


class ExactTokenScopeTests(unittest.TestCase):
    def test_scope_alias_cannot_override_scope_parsing(self):
        class ScopeAlias(str):
            def split(self, *args, **kwargs):
                return ["market.read"]

        with self.assertRaisesRegex(TokenDenied, "SCOPE_INVALID"):
            TokenPolicy(fixture_client(), ScopeAlias("trade"), False)
        policy = TokenPolicy(fixture_client(), "market.read", False)
        with self.assertRaisesRegex(TokenDenied, "SCOPE_INVALID"):
            validated_scopes({"scope": ScopeAlias("trade")}, policy)
        self.assertEqual(validated_scopes({"scope": "market.read"}, policy),
                         frozenset({"market.read"}))
