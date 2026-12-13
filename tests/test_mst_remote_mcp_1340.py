import unittest

from scripts.mst_remote_mcp_token1179 import TokenDenied, prepare_refresh, rotated_lease
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1187 import rotation_body
from test_mst_remote_mcp_1173 import NOW


class StandaloneRefreshIntentTypeTests(unittest.TestCase):
    def test_equal_bool_or_mutable_bytes_denied(self):
        for field, value in (("generation", False), ("body", None)):
            lease = fixture_lease()
            intent = prepare_refresh(lease, NOW)
            object.__setattr__(intent, field, bytearray(intent.body) if value is None else value)
            with self.assertRaises(TokenDenied):
                rotated_lease(lease, intent, rotation_body(), NOW)
        lease = fixture_lease()
        self.assertEqual(rotated_lease(lease, prepare_refresh(lease, NOW), rotation_body(), NOW).generation, 1)
