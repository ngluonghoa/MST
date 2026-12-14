import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from scripts.mst_remote_mcp_token1179 import TokenDenied, extract_tokens, validated_expiry, validated_scopes, InMemoryRefreshGuard, bearer_value
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, CallbackCode, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class DirectTokenErrorTests(unittest.TestCase):
    def test_error_envelope_cannot_supply_success_fields(self):
        p = fixture_lease().policy
        obj = {"error": "invalid_grant", "access_token": "fake", "token_type": "Bearer", "scope": "market.read", "expires_in": 60}
        for f in (lambda: extract_tokens(obj, p), lambda: validated_expiry(obj, p, NOW), lambda: validated_scopes(obj, p)):
            with self.assertRaisesRegex(TokenDenied, "TOKEN_RESPONSE_AMBIGUOUS"):
                f()
        with self.assertRaisesRegex(TokenDenied, "TOKEN_GRANT_DENIED"):
            validated_expiry({"error": "invalid_grant", "expires_in": 60}, p, NOW)
