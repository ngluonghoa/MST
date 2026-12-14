import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_token1179 import InMemoryRefreshGuard, TokenDenied, TokenLease
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class RefreshAtomicBeginTests(unittest.TestCase):
    def test_failed_pin_discards_held_lease(self):
        g=InMemoryRefreshGuard(fixture_lease())
        original=g._snapshot
        def snapshot(v):
            if type(v) is TokenLease:
                return original(v)
            raise ValueError("fixture")
        with patch.object(g,"_snapshot",side_effect=snapshot):
            with self.assertRaisesRegex(ValueError,"fixture"):
                g.begin(NOW)
        self.assertIsNone(g._pending)
        self.assertIsNone(g._lease)
        with self.assertRaisesRegex(TokenDenied,"REFRESH_GUARD_HOLD"):
            g.begin(NOW)
        self.assertEqual(InMemoryRefreshGuard(fixture_lease()).begin(NOW).generation,0)
