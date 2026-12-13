import unittest
from datetime import datetime, timezone

from scripts.mst_remote_mcp_token1179 import TokenDenied, bearer_value, prepare_refresh, validated_expiry
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW


class ExactTokenClockTests(unittest.TestCase):
    def test_datetime_subclass_is_not_trusted_clock_identity(self):
        class ClockAlias(datetime):
            pass

        l = fixture_lease()
        now = ClockAlias.fromtimestamp(NOW.timestamp(), tz=timezone.utc)
        with self.assertRaisesRegex(TokenDenied, "TOKEN_CLOCK_DENIED"):
            bearer_value(l, l.policy.client, l.policy.client.resource, now)
        with self.assertRaisesRegex(TokenDenied, "TOKEN_CLOCK_DENIED"):
            prepare_refresh(l, now)
        with self.assertRaisesRegex(TokenDenied, "TOKEN_CLOCK_DENIED"):
            validated_expiry({"expires_in": 60}, l.policy, now)
        self.assertEqual(bearer_value(l, l.policy.client, l.policy.client.resource, NOW),
                         "Bearer fake-access")
