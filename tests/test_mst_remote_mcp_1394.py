import unittest
from scripts.mst_remote_mcp_dcr1199 import RegistrationPolicy, RegistrationDenied
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata
from test_mst_remote_mcp_1199 import policy

class DirectRegistrationProviderTests(unittest.TestCase):
    def test_exact_provider_and_endpoint_record(self):
        p = policy()
        class ProviderAlias(str):
            pass
        class EndpointAlias(AuthorizationMetadata):
            pass
        e = p.endpoints
        for provider, endpoints in ((ProviderAlias("VCBS"), e),
                                    ("VCBS", EndpointAlias(e.issuer, e.authorization_endpoint, e.token_endpoint, e.registration_endpoint))):
            with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_PROVIDER_DENIED"):
                RegistrationPolicy(provider, endpoints, p.capabilities)
        self.assertEqual(RegistrationPolicy("VCBS", e, p.capabilities), p)
