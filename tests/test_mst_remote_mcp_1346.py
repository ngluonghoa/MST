import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_dnse1229 import prepare_dnse_authorization, require_authorization_intent, QualificationDenied
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW


class DnseAuthorizationIntentIdentityTests(unittest.TestCase):
    def test_equal_string_subclass_is_not_exact_intent(self):
        class Text(str):
            pass
        intent = prepare_dnse_authorization(token_policy(), NOW)
        with self.assertRaises(QualificationDenied):
            require_authorization_intent(replace(intent, url=Text(intent.url)), NOW)
        require_authorization_intent(intent, NOW)
