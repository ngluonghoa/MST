import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from scripts.mst_remote_mcp_token1179 import TokenDenied, extract_tokens, validated_expiry, validated_scopes, InMemoryRefreshGuard, bearer_value
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, CallbackCode, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class BearerClockRangeTests(unittest.TestCase):
    def test_margin_cannot_underflow_datetime(self):
        start = datetime.min.replace(tzinfo=timezone.utc)
        lease = replace(fixture_lease(), received_at=start, expires_at=start + timedelta(seconds=1))
        c = lease.policy.client
        with self.assertRaisesRegex(TokenDenied, "LEASE_UNUSABLE"):
            bearer_value(lease, c, c.resource, start, safety_seconds=5)
        self.assertEqual(bearer_value(lease, c, c.resource, start, safety_seconds=0), "Bearer fake-access")
