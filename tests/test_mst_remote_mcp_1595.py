import unittest
from scripts.mst_remote_mcp_dcr1199 import RedirectBinding, RegistrationDenied, registration_metadata
from test_mst_remote_mcp_1199 import policy, REDIRECT


class ExplicitRegistrationRefreshTests(unittest.TestCase):
    def test_missing_refresh_policy_does_not_restore_default(self):
        p = policy()
        binding = RedirectBinding(p, REDIRECT)
        self.assertEqual(registration_metadata(binding)["grant_types"], ["authorization_code"])
        object.__delattr__(p, "allow_refresh")
        with self.assertRaisesRegex(RegistrationDenied, "REDIRECT_BINDING_REQUIRED"):
            registration_metadata(binding)
