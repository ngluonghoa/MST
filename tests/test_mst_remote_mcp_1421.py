import unittest
from scripts.mst_remote_mcp_dnse1229 import registered_token_policy, QualificationDenied
from scripts.mst_remote_mcp_dcr1199 import RegistrationIntent
from test_mst_remote_mcp_1235 import registered

class DirectDnseRegistrationIdentityTests(unittest.TestCase):
    def test_nonexact_intent_and_missing_binding(self):
        q, intent, body = registered()
        class Alias(RegistrationIntent):
            pass
        for bad in (Alias(intent.binding, intent.endpoint, intent.body, intent.content_type),
                    RegistrationIntent(None, intent.endpoint, intent.body, intent.content_type)):
            with self.assertRaisesRegex(QualificationDenied, "DNSE_REGISTRATION_BINDING_DENIED"):
                registered_token_policy(q, bad, 201, "application/json", body,
                                        requested_scopes="fictional.read", allow_refresh=True)
        self.assertTrue(registered_token_policy(q, intent, 201, "application/json", body,
                        requested_scopes="fictional.read", allow_refresh=True).allow_refresh)
