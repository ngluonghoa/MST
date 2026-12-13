import unittest
from scripts.mst_remote_mcp_dcr1199 import RegistrationPolicy, RedirectBinding, RegistrationDenied
from test_mst_remote_mcp_1199 import policy, REDIRECT

class DirectRedirectPolicyTests(unittest.TestCase):
    def test_nested_policy_revalidation(self):
        p = policy()
        class PolicyAlias(RegistrationPolicy):
            pass
        with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_POLICY_REQUIRED"):
            RedirectBinding(PolicyAlias(p.provider, p.endpoints, p.capabilities), REDIRECT)
        self.assertEqual(RedirectBinding(p, REDIRECT).redirect_uri, REDIRECT)
        object.__setattr__(p, "provider", "SSI")
        with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_PROVIDER_DENIED"):
            RedirectBinding(p, REDIRECT)
