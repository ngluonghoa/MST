import unittest
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1246 import qualified
from test_mst_remote_mcp_1247 import REDIRECT

class RegistrationQualificationBindingTests(unittest.TestCase):
    def test_equivalent_but_changed_qualification_bytes_held(self):
        q = qualified()
        g = ObservedRegistrationGuard(q, REDIRECT)
        i = g.begin()
        object.__setattr__(q, "resource", q.resource + b" ")
        require_qualified(q)
        reply = decode_metadata(i.body)
        reply["client_id"] = "fictional-client"
        with self.assertRaisesRegex(ObservedDenied, "OBSERVED_REGISTRATION_DRIFT"):
            g.complete(i, 201, "application/json", canonical_bytes(reply))
        with self.assertRaises(ValueError):
            g.begin()
