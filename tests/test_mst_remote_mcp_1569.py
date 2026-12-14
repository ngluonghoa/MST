import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_dcr1199 import RegistrationDenied
from test_mst_remote_mcp_1199 import policy


class RegistrationEndpointIdentityTests(unittest.TestCase):
    def test_missing_endpoint_denied(self):
        for field in ("issuer","authorization_endpoint","token_endpoint","registration_endpoint"):
            p = policy()
            object.__delattr__(p.endpoints,field)
            with self.assertRaisesRegex(RegistrationDenied,"REGISTRATION_ENDPOINT_DENIED"):
                replace(p)
