import unittest
from datetime import datetime, timezone
from scripts.mst_remote_mcp_dnse1229 import prepare_dnse_authorization, require_authorization_intent, QualificationDenied
from test_mst_remote_mcp_1235 import token_policy

class DirectDnseAuthorizationBindingTests(unittest.TestCase):
    def test_invalid_nested_client_denied_before_dereference(self):
        policy = token_policy()
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        intent = prepare_dnse_authorization(policy, now)
        require_authorization_intent(intent, now)
        object.__setattr__(policy, "client", None)
        with self.assertRaisesRegex(QualificationDenied, "DNSE_AUTHORIZATION_BINDING_DENIED"):
            require_authorization_intent(intent, now)
