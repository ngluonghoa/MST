import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1248 import registered

def token_policy(name="VCBS", refresh=False):
    return observed_token_policy(registered(name,refresh),"fictional.read")

class ObservedTokenPolicyTests(unittest.TestCase):
    def test_no_implicit_refresh_or_scope(self):
        v=token_policy()
        d=token_policy("DNSE",True)
        self.assertFalse(v.policy.allow_refresh)
        self.assertTrue(d.policy.allow_refresh)
        with self.assertRaises(ObservedDenied):
            require_token_policy(replace(v,policy=replace(v.policy,allow_refresh=True)))
        with self.assertRaises(ValueError):
            observed_token_policy(v.registered,"")
