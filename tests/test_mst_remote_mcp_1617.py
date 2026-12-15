import unittest
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_dcr1199 import (
    RegistrationDenied, RegistrationPolicy, RedirectBinding, registration_metadata, validate_registration_echo,
)


class DirectRegistrationEchoWireTests(unittest.TestCase):
    def test_unknown_echo_fields_cannot_escape_json_domain(self):
        p = "https://mcp.dnse.com.vn"
        b = RedirectBinding(RegistrationPolicy("DNSE",
            AuthorizationMetadata(p, p + "/authorize", p + "/token", p + "/register"),
            AdvertisedCapabilities(True, True, True, True, True)),
            "https://example.com/callback")
        valid = registration_metadata(b)
        validate_registration_echo(b, valid)
        for extra in ({"nested": {1: "bad"}}, [False] * 15000):
            with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_ECHO_MISMATCH"):
                validate_registration_echo(b, dict(valid, vendor=extra))
