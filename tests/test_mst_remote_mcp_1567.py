import unittest
from scripts.mst_remote_mcp_dcr1199 import RegistrationDenied, validate_registration_echo
from test_mst_remote_mcp_1205 import binding, response


class RegistrationEchoCardinalityTests(unittest.TestCase):
    def test_exact_expected_length(self):
        validate_registration_echo(binding(),response())
        obj = response()
        obj["redirect_uris"] = obj["redirect_uris"] * 4096
        with self.assertRaisesRegex(RegistrationDenied,"REGISTRATION_ECHO_MISMATCH"):
            validate_registration_echo(binding(),obj)
