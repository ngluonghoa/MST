import unittest

from scripts.mst_remote_mcp_token1179 import (
    TokenDenied, TokenPolicy, extract_tokens, validated_expiry, validated_scopes,
)
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class DirectTokenObjectTests(unittest.TestCase):
    def test_nonexact_mapping_is_denied_before_field_access(self):
        class MappingAlias(dict):
            def get(self, *args):
                raise AssertionError("must not access coercive mapping")

        class KeyAlias(str):
            pass

        policy = TokenPolicy(fixture_client(), "market.read", False)
        fields = {"token_type": "Bearer", "access_token": "fixture",
                  "expires_in": 60, "scope": "market.read"}
        for obj in (None, MappingAlias(fields), {KeyAlias("scope"): "market.read", **fields}):
            for call in (lambda: extract_tokens(obj, policy),
                         lambda: validated_expiry(obj, policy, NOW),
                         lambda: validated_scopes(obj, policy)):
                with self.assertRaisesRegex(TokenDenied, "TOKEN_RESPONSE_INVALID"):
                    call()
        self.assertEqual(extract_tokens(fields, policy).access_token, "fixture")
        self.assertEqual(validated_scopes(fields, policy), frozenset({"market.read"}))

    def test_coercive_token_type_cannot_override_bearer_comparison(self):
        class KindAlias(str):
            def lower(self):
                return "bearer"

        policy = TokenPolicy(fixture_client(), "market.read", False)
        with self.assertRaisesRegex(TokenDenied, "TOKEN_TYPE_DENIED"):
            extract_tokens({"token_type": KindAlias("Basic"), "access_token": "fixture"},
                           policy)
