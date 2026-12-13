import unittest

from scripts.mst_remote_mcp_runtime1189 import LegacyCapabilities, LegacySession, prepare_read_call
from scripts.mst_remote_mcp_token1179 import TokenDenied
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1195 import reviewed_fixture
from test_mst_remote_mcp_1173 import NOW


class StandaloneReadLeaseTests(unittest.TestCase):
    def test_invalid_lease_is_denied_before_any_policy_access(self):
        class InvalidLease:
            @property
            def policy(self):
                raise AssertionError("policy must not be inspected")

        review, inventory = reviewed_fixture()
        session = LegacySession(LegacyCapabilities("2025-11-25", True, False))
        lease = fixture_lease()
        object.__setattr__(lease, "policy", None)
        for invalid in (InvalidLease(), object(), lease):
            with self.assertRaisesRegex(TokenDenied, "LEASE_INVALID"):
                prepare_read_call(invalid, session, review, inventory, (), {}, 3, NOW)
        self.assertEqual(prepare_read_call(fixture_lease(), session, review,
                                           inventory, (), {}, 3, NOW).request_id, 3)
