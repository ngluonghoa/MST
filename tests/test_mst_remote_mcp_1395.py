import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_dcr1199 import RegistrationPolicy, RegistrationDenied
from scripts.mst_remote_mcp_discovery1159 import AdvertisedCapabilities
from test_mst_remote_mcp_1199 import policy

class DirectRegistrationCapabilityTests(unittest.TestCase):
    def test_no_nonboolean_or_subclass_capability(self):
        p = policy()
        class CapabilityAlias(AdvertisedCapabilities):
            pass
        for caps in (replace(p.capabilities, refresh_token=0), CapabilityAlias(True, True, True, False, True)):
            with self.assertRaisesRegex(RegistrationDenied, "REGISTRATION_CAPABILITY_UNVERIFIED"):
                RegistrationPolicy(p.provider, p.endpoints, caps)
        self.assertFalse(RegistrationPolicy(p.provider, p.endpoints, p.capabilities).allow_refresh)
