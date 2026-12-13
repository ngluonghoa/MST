import unittest
from scripts.mst_remote_mcp_dcr1199 import RedirectBinding, RegistrationDenied, registration_metadata, validate_registration_echo
from test_mst_remote_mcp_1199 import policy, REDIRECT

class DirectRegistrationEchoTests(unittest.TestCase):
    def test_reject_coercive_echo_shapes(self):
        class AlwaysEqual:
            def __eq__(self, other):
                return True
            def __ne__(self, other):
                return False
        class ListAlias(list):
            pass
        class TextAlias(str):
            pass
        b = RedirectBinding(policy(), REDIRECT)
        good = registration_metadata(b)
        validate_registration_echo(b, good)
        for key, value in (("redirect_uris", AlwaysEqual()), ("grant_types", ListAlias(["authorization_code"])),
                           ("response_types", [TextAlias("code")]), ("token_endpoint_auth_method", TextAlias("none"))):
            with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_ECHO_MISMATCH"):
                validate_registration_echo(b, dict(good, **{key: value}))
