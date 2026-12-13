import unittest

from scripts.mst_remote_mcp_token1179 import SecretTokens, TokenDenied, TokenPolicy, extract_tokens
from test_mst_remote_mcp_1170 import fixture_client


class ExactSecretTokenTests(unittest.TestCase):
    def test_equal_secret_alias_is_not_immutable_wire_identity(self):
        class TokenAlias(str):
            pass

        policy = TokenPolicy(fixture_client(), "market.read", True)
        for access, refresh in ((TokenAlias("access-fixture"), "refresh-fixture"),
                                ("access-fixture", TokenAlias("refresh-fixture"))):
            with self.assertRaisesRegex(TokenDenied, "TOKEN_VALUE_INVALID"):
                SecretTokens(access, refresh)
            with self.assertRaisesRegex(TokenDenied, "TOKEN_VALUE_INVALID"):
                extract_tokens({"token_type": "Bearer", "access_token": access,
                                "refresh_token": refresh}, policy)
        self.assertEqual(SecretTokens("access-fixture").access_token, "access-fixture")
