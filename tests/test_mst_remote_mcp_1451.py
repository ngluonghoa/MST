import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from scripts.mst_remote_mcp_token1179 import TokenDenied, extract_tokens, validated_expiry, validated_scopes, InMemoryRefreshGuard, bearer_value
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, CallbackCode, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class DirectCallbackSessionTests(unittest.TestCase):
    def test_malformed_nested_session_rejected_at_record_creation(self):
        s = new_session(fixture_client(), NOW)
        self.assertEqual(CallbackCode(s, "fake-code").session, s)
        object.__setattr__(s, "state", "")
        with self.assertRaisesRegex(OAuthDenied, "SESSION_INVALID"):
            CallbackCode(s, "fake-code")
        with self.assertRaisesRegex(OAuthDenied, "SESSION_INVALID"):
            CallbackCode(None, "fake-code")
