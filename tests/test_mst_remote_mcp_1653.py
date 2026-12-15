import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_dnse1229 import registration_binding, QualificationDenied
from test_mst_remote_mcp_1233 import qualified
from test_mst_remote_mcp_1234 import REDIRECT

class IncompleteDnseCapabilitiesTests(unittest.TestCase):
    def test_missing_capability_fixed_denial(self):
        q = qualified()
        caps = replace(q.capabilities)
        object.__delattr__(caps, "refresh_token")
        with self.assertRaisesRegex(QualificationDenied, "DNSE_QUALIFICATION_DENIED"):
            registration_binding(replace(q, capabilities=caps), REDIRECT)
