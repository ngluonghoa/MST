import unittest

from scripts.mst_remote_mcp_token1179 import TokenDenied, bearer_value, prepare_refresh
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW


class TokenLeaseConsumptionTests(unittest.TestCase):
    def test_bearer_and_refresh_reject_invalid_mutated_secrets(self):
        for field, bad in (("access_token", "fixture\r\ninvalid"), ("refresh_token", "")):
            lease = fixture_lease()
            object.__setattr__(lease.secrets, field, bad)
            with self.assertRaises(TokenDenied):
                bearer_value(lease, lease.policy.client, lease.policy.client.resource, NOW)
            with self.assertRaises(TokenDenied):
                prepare_refresh(lease, NOW)

    def test_inconsistent_scope_and_forged_endpoint_denied(self):
        for attr, bad in (("requested_scopes", "other"), ("max_access_seconds", 0)):
            lease = fixture_lease()
            object.__setattr__(lease.policy, attr, bad)
            with self.assertRaises(TokenDenied):
                prepare_refresh(lease, NOW)
        lease = fixture_lease()
        object.__setattr__(lease.policy.client, "token_endpoint", "https://example.invalid/token")
        with self.assertRaises(TokenDenied):
            prepare_refresh(lease, NOW)
        good = fixture_lease()
        self.assertEqual(bearer_value(good, good.policy.client, good.policy.client.resource, NOW),
                         "Bearer fake-access")
