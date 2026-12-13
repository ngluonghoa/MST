import unittest

from scripts.mst_remote_mcp_http1219 import prepare_initialize
from scripts.mst_remote_mcp_token1179 import TokenDenied
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW


class HttpWireLeaseTests(unittest.TestCase):
    def test_initialize_rejects_invalid_lease_before_policy_dereference(self):
        class LeaseAlias:
            @property
            def policy(self):
                raise AssertionError("must not inspect nonexact lease")

        lease = fixture_lease()
        object.__setattr__(lease, "policy", None)
        for invalid in (LeaseAlias(), lease, None):
            with self.assertRaisesRegex(TokenDenied, "LEASE_INVALID"):
                prepare_initialize(invalid, 1, NOW)
        self.assertEqual(prepare_initialize(fixture_lease(), 1, NOW).request_id, 1)
