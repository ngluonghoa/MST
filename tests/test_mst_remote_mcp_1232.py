import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_dcr1199 import *
from test_mst_remote_mcp_1231 import policy
class DnseRefreshDcrTests(unittest.TestCase):
    def test_refresh_explicit_and_echo(self):
        p=policy()
        self.assertEqual(registration_metadata(RedirectBinding(p,"https://example.org/callback"))["grant_types"],["authorization_code"])
        b=RedirectBinding(replace(p,allow_refresh=True),"https://example.org/callback")
        obj=registration_metadata(b)
        self.assertEqual(obj["grant_types"],["authorization_code","refresh_token"])
        validate_registration_echo(b,obj)
        obj["grant_types"]=["authorization_code"]
        with self.assertRaises(RegistrationDenied):
            validate_registration_echo(b,obj)
        with self.assertRaises(RegistrationDenied):
            replace(p,allow_refresh=True,capabilities=replace(p.capabilities,refresh_token=False))
