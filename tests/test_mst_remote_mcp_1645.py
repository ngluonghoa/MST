import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_dnse1229 import registered_token_policy, QualificationDenied
from test_mst_remote_mcp_1235 import registered

class IncompleteRegistrationIntentTests(unittest.TestCase):
    def test_missing_fields_denied_before_policy_work(self):
        for field in ("binding", "endpoint", "body", "content_type"):
            q, intent, body = registered()
            object.__delattr__(intent, field)
            with patch("scripts.mst_remote_mcp_dnse1229.registration_binding", side_effect=AssertionError("late denial")):
                with self.assertRaisesRegex(QualificationDenied, "DNSE_REGISTRATION_BINDING_DENIED"):
                    registered_token_policy(q, intent, 201, "application/json", body, requested_scopes="fictional.read", allow_refresh=True)
