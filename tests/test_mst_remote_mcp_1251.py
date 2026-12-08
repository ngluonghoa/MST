import unittest
from dataclasses import replace
from urllib.parse import urlencode
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1249 import token_policy
from test_mst_remote_mcp_1250 import NOW

def callback(a):
    c=a.policy.policy.client
    return c.redirect_uri+"?"+urlencode({"state":a.session.state,"iss":c.issuer,"code":"fictional-code"})
def body(refresh=False, access="fictional-access", refresh_value="fictional-refresh"):
    p={"access_token":access,"scope":"fictional.read","token_type":"Bearer","expires_in":120}
    if refresh:
        p["refresh_token"]=refresh_value
    return canonical_bytes(p)
def lease(name="VCBS",refresh=False):
    a=observed_authorization(token_policy(name,refresh),NOW)
    g=ObservedCodeGuard(a,NOW)
    return g.complete(g.begin(callback(a),NOW),body(refresh),NOW)

class ObservedCodeTests(unittest.TestCase):
    def test_one_use_callback_and_lease(self):
        a=observed_authorization(token_policy(),NOW)
        g=ObservedCodeGuard(a,NOW)
        p=g.begin(callback(a),NOW)
        with self.assertRaises(ObservedDenied):
            g.complete(replace(p),body(),NOW)
        self.assertEqual(g.complete(p,body(),NOW).lease.generation,0)
        with self.assertRaises(ObservedDenied):
            g.complete(p,body(),NOW)
    def test_vcbs_refresh_response_denied_terminally(self):
        a=observed_authorization(token_policy(),NOW)
        g=ObservedCodeGuard(a,NOW)
        p=g.begin(callback(a),NOW)
        with self.assertRaises(ValueError):
            g.complete(p,body(True),NOW)
        with self.assertRaises(ObservedDenied):
            g.begin(callback(a),NOW)
