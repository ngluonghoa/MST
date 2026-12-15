import unittest
from scripts.mst_remote_mcp_dnse1229 import prepare_dnse_authorization, require_authorization_intent, QualificationDenied
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW

class IncompleteAuthorizationIntentTests(unittest.TestCase):
    def test_missing_fields_fixed_denial(self):
        for field in ("policy", "session", "url"):
            intent = prepare_dnse_authorization(token_policy(), NOW)
            object.__delattr__(intent, field)
            with self.assertRaisesRegex(QualificationDenied, "DNSE_AUTHORIZATION_BINDING_DENIED"):
                require_authorization_intent(intent, NOW)
