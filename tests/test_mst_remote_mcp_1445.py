import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, TokenLease, SecretTokens, bearer_value
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class DirectLeaseRecordTests(unittest.TestCase):
    def test_subclass_records_denied(self):
        lease = fixture_lease()
        class PolicyAlias(TokenPolicy):
            pass
        class SecretAlias(SecretTokens):
            pass
        for changes in ({"policy": PolicyAlias(**vars(lease.policy))},
                        {"secrets": SecretAlias(**vars(lease.secrets))}):
            with self.assertRaisesRegex(TokenDenied, "LEASE_INVALID"):
                replace(lease, **changes)
        self.assertEqual(replace(lease), lease)
