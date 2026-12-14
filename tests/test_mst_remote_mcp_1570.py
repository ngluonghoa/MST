import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_dcr1199 import RegistrationDenied
from test_mst_remote_mcp_1199 import policy


class RegistrationCapabilityIdentityTests(unittest.TestCase):
    def test_missing_capability_denied(self):
        for field in ("refresh_token","authorization_code","pkce_s256","dynamic_registration","public_client"):
            p = policy()
            object.__delattr__(p.capabilities,field)
            with self.assertRaisesRegex(RegistrationDenied,"REGISTRATION_CAPABILITY_UNVERIFIED"):
                replace(p)
