import unittest
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, extract_tokens, validated_expiry, validated_scopes
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class DirectTokenExtensionBudgetTests(unittest.TestCase):
    def test_unknown_extensions_are_bounded_json(self):
        p = TokenPolicy(fixture_client(), "market.read", False)
        obj = {"token_type": "Bearer", "access_token": "fictional-access", "scope": "market.read", "expires_in": 60}
        calls = (lambda d: extract_tokens(d, p), lambda d: validated_expiry(d, p, NOW), lambda d: validated_scopes(d, p))
        for call in calls:
            call({**obj, "ext": {"x": [1, None, True, 1.5, "ok"]}})
        cycle = []
        cycle.append(cycle)
        for bad in (object(), {1: "x"}, float("nan"), ["\ud800"], [0] * 65537, {"x": "a" * 65537}, 1 << 300000, cycle):
            for call in calls:
                with self.assertRaisesRegex(TokenDenied, "TOKEN_RESPONSE_INVALID"):
                    call({**obj, "ext": bad})
