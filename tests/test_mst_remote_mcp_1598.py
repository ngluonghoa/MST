import unittest
from scripts.mst_remote_mcp_dcr1199 import RedirectBinding, RegistrationDenied, registration_metadata, validate_registration_echo
from test_mst_remote_mcp_1199 import policy, REDIRECT


class RegistrationEchoCardinalityTests(unittest.TestCase):
    def test_oversized_direct_echo_denied(self):
        binding = RedirectBinding(policy(), REDIRECT)
        expected = registration_metadata(binding)
        validate_registration_echo(binding, expected)
        obj = {str(n): None for n in range(65537)}
        obj.update(expected)
        with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_ECHO_MISMATCH"):
            validate_registration_echo(binding, obj)
