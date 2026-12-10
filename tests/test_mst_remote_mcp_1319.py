import unittest
from datetime import timedelta

from scripts.mst_remote_mcp_token1179 import InMemoryRefreshGuard, TokenDenied
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1187 import rotation_body
from test_mst_remote_mcp_1173 import NOW


class StandaloneRefreshClockTests(unittest.TestCase):
    def test_response_cannot_predate_request(self):
        g = InMemoryRefreshGuard(fixture_lease())
        p = g.begin(NOW + timedelta(seconds=3))
        with self.assertRaisesRegex(TokenDenied, "REFRESH_CLOCK_ROLLBACK"):
            g.complete(p, rotation_body(), NOW + timedelta(seconds=2))
        self.assertIsNone(g._last_now)
        with self.assertRaises(TokenDenied):
            g.begin(NOW + timedelta(seconds=4))

    def test_rotation_advances_clock(self):
        g = InMemoryRefreshGuard(fixture_lease())
        p = g.begin(NOW + timedelta(seconds=1))
        new = g.complete(p, rotation_body(), NOW + timedelta(seconds=2))
        self.assertEqual(new.generation, 1)
        with self.assertRaisesRegex(TokenDenied, "REFRESH_CLOCK_ROLLBACK"):
            g.begin(NOW + timedelta(seconds=1))
