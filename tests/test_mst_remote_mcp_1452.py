import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from scripts.mst_remote_mcp_token1179 import TokenDenied, extract_tokens, validated_expiry, validated_scopes, InMemoryRefreshGuard, bearer_value
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, CallbackCode, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class OAuthSessionClockRangeTests(unittest.TestCase):
    def test_overflow_has_fixed_diagnostic(self):
        with self.assertRaisesRegex(OAuthDenied, "SESSION_TTL_DENIED"):
            new_session(fixture_client(), datetime.max.replace(tzinfo=timezone.utc), 1)
        s = new_session(fixture_client(), NOW, 1)
        self.assertEqual(s.expires_at, NOW + timedelta(seconds=1))
