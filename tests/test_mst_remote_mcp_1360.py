import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_observed1244 import observed_authorization, require_authorization, ObservedDenied
from test_mst_remote_mcp_1249 import token_policy
from test_mst_remote_mcp_1250 import NOW


class ObservedAuthorizationIdentityTests(unittest.TestCase):
    def test_equal_subclass_url_is_not_exact_authorization(self):
        class Text(str):
            pass

        a = observed_authorization(token_policy(), NOW)
        with self.assertRaises(ObservedDenied):
            require_authorization(replace(a, url=Text(a.url)), NOW)
        require_authorization(a, NOW)
