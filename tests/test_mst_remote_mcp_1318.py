import unittest

from scripts.mst_remote_mcp_token1179 import InMemoryRefreshGuard, TokenDenied, prepare_refresh
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1187 import rotation_body
from test_mst_remote_mcp_1173 import NOW


class StandaloneRefreshPinTests(unittest.TestCase):
    def test_coherent_refresh_token_and_wire_rewrite_is_held(self):
        lease = fixture_lease()
        g = InMemoryRefreshGuard(lease)
        p = g.begin(NOW)
        object.__setattr__(lease.secrets, "refresh_token", "changed-refresh")
        object.__setattr__(p, "body", prepare_refresh(lease, NOW).body)
        with self.assertRaises(TokenDenied):
            g.complete(p, rotation_body(), NOW)
        self.assertIsNone(g._lease)
        self.assertIsNone(g._lease_pin)
        with self.assertRaises(TokenDenied):
            g.begin(NOW)

    def test_returned_rotation_handle_cannot_change_next_request(self):
        g = InMemoryRefreshGuard(fixture_lease())
        lease = g.complete(g.begin(NOW), rotation_body(), NOW)
        object.__setattr__(lease.secrets, "refresh_token", "changed-refresh")
        with self.assertRaises(TokenDenied):
            g.begin(NOW)
        self.assertIsNone(g._lease)
