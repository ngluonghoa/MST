import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_observed1244 import ObservedDenied, observed_authorization, observed_token_policy, require_authorization
from test_mst_remote_mcp_1248 import registered
from test_mst_remote_mcp_1250 import NOW

class ObservedAuthorizationDiagnosticTests(unittest.TestCase):
    def test_corrupt_nested_session_fixed_diagnostic(self):
        a = observed_authorization(observed_token_policy(registered(),"read"),NOW)
        require_authorization(a,NOW)
        object.__setattr__(a.session,"client",None)
        with self.assertRaisesRegex(ObservedDenied,"OBSERVED_AUTHORIZATION_DENIED"):
            require_authorization(a,NOW)
