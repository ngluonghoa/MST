import unittest
from datetime import datetime, timezone

from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class ExactOAuthClockTests(unittest.TestCase):
    def test_datetime_alias_is_denied_before_session_creation(self):
        class ClockAlias(datetime):
            pass

        now = ClockAlias.fromtimestamp(NOW.timestamp(), tz=timezone.utc)
        with self.assertRaisesRegex(OAuthDenied, "UTC_CLOCK_REQUIRED"):
            new_session(fixture_client(), now)
        self.assertEqual(new_session(fixture_client(), NOW).created_at, NOW)
