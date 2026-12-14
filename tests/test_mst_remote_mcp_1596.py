import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_dcr1199 import RedirectBinding, RegistrationDenied, prepare_registration, registered_client
from test_mst_remote_mcp_1199 import policy, REDIRECT


class ExplicitRegistrationMediaTests(unittest.TestCase):
    def test_missing_media_denied_before_response_parse(self):
        intent = prepare_registration(RedirectBinding(policy(), REDIRECT))
        self.assertEqual(intent.content_type, "application/json")
        object.__delattr__(intent, "content_type")
        with patch("scripts.mst_remote_mcp_dcr1199.registration_response") as parse:
            with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_INTENT_MISMATCH"):
                registered_client(intent, 201, "application/json", b"{}")
            parse.assert_not_called()
