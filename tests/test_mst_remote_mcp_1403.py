import unittest
from datetime import datetime, timezone
from scripts.mst_remote_mcp_dnse1229 import prepare_dnse_authorization, QualificationDenied
from scripts.mst_remote_mcp_token1179 import TokenPolicy
from test_mst_remote_mcp_1235 import token_policy

class DirectDnseAuthorizationPolicyTests(unittest.TestCase):
    def test_revalidate_exact_policy_before_client_access(self):
        p = token_policy()
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.assertEqual(prepare_dnse_authorization(p, now).policy, p)
        class PolicyAlias(TokenPolicy):
            pass
        alias = PolicyAlias(p.client, p.requested_scopes, p.allow_refresh, p.max_access_seconds)
        with self.assertRaisesRegex(QualificationDenied, "DNSE_TOKEN_POLICY_DENIED"):
            prepare_dnse_authorization(alias, now)
        object.__setattr__(p, "client", None)
        with self.assertRaisesRegex(QualificationDenied, "DNSE_TOKEN_POLICY_DENIED"):
            prepare_dnse_authorization(p, now)
