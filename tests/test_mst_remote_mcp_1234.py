import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_dnse1229 import *
from test_mst_remote_mcp_1233 import qualified
REDIRECT="https://example.org/oauth/callback"
class BindingTests(unittest.TestCase):
    def test_binding_and_drift(self):
        q=qualified()
        b=registration_binding(q,REDIRECT,allow_refresh=True)
        self.assertTrue(b.policy.allow_refresh)
        self.assertEqual(b.policy.provider,"DNSE")
        with self.assertRaises(QualificationDenied):
            registration_binding(replace(q,capabilities=replace(q.capabilities,refresh_token=False)),REDIRECT)
        with self.assertRaises(ValueError):
            registration_binding(q,"http://example.org/oauth/callback")
