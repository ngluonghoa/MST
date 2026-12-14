import unittest
from scripts.mst_remote_mcp_token1179 import TokenDenied, prepare_refresh, rotated_lease
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW


class IncompleteRefreshIntentTests(unittest.TestCase):
    def test_missing_fields_rejected_before_response_decode(self):
        lease = fixture_lease()
        for field in ("endpoint","generation","body"):
            intent = prepare_refresh(lease, NOW)
            object.__delattr__(intent, field)
            with self.assertRaisesRegex(TokenDenied, "REFRESH_INTENT_MISMATCH"):
                rotated_lease(lease, intent, b"invalid", NOW)
