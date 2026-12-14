import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from scripts.mst_remote_mcp_token1179 import TokenDenied, extract_tokens, validated_expiry, validated_scopes, InMemoryRefreshGuard, bearer_value
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, CallbackCode, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class RefreshGuardInitialLeaseTests(unittest.TestCase):
    def test_invalid_lease_rejected_before_guard_state(self):
        lease = fixture_lease()
        object.__setattr__(lease, "generation", False)
        with self.assertRaisesRegex(TokenDenied, "LEASE_INVALID"):
            InMemoryRefreshGuard(lease)
        self.assertEqual(InMemoryRefreshGuard(fixture_lease()).begin(NOW).generation, 0)
