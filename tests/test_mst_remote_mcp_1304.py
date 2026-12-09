import unittest
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1246 import qualified
from test_mst_remote_mcp_1247 import REDIRECT

class RegistrationIntentBindingTests(unittest.TestCase):
    def test_coherent_redirect_and_body_rewrite_is_denied(self):
        g = ObservedRegistrationGuard(qualified(), REDIRECT)
        i = g.begin()
        object.__setattr__(i.binding, "redirect_uri", "https://example.org/changed")
        object.__setattr__(i, "body", prepare_registration(i.binding).body)
        reply = decode_metadata(i.body)
        reply["client_id"] = "fictional-client"
        with self.assertRaisesRegex(ObservedDenied, "OBSERVED_REGISTRATION_DRIFT"):
            g.complete(i, 201, "application/json", canonical_bytes(reply))
        self.assertIsNone(g._intent_pin)
        with self.assertRaises(ValueError):
            g.begin()
