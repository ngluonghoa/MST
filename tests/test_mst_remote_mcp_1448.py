import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, TokenLease, SecretTokens, bearer_value
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class BearerClientIdentityTests(unittest.TestCase):
    def test_equal_alias_cannot_receive_bearer_value(self):
        class Alias(str):
            pass
        lease = fixture_lease()
        client = replace(lease.policy.client)
        object.__setattr__(client, "client_id", Alias(client.client_id))
        with self.assertRaisesRegex(TokenDenied, "BEARER_TARGET_DENIED"):
            bearer_value(lease, client, client.resource, NOW)
        self.assertEqual(bearer_value(lease, lease.policy.client, lease.policy.client.resource, NOW), "Bearer fake-access")
