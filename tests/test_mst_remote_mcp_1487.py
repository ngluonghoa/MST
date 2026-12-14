import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_observed1244 import ObservedDenied, require_client
from test_mst_remote_mcp_1248 import registered

class ObservedNestedRegistrationTests(unittest.TestCase):
    def test_malformed_binding_denied_before_access(self):
        c = registered()
        with self.assertRaisesRegex(ObservedDenied,"OBSERVED_CLIENT_DENIED"):
            require_client(replace(c,intent=replace(c.intent,binding=None)))
        self.assertEqual(require_client(c),c)
