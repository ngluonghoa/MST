import unittest
import json
from scripts.mst_remote_mcp_dnse1229 import *
from scripts.mst_remote_mcp_dcr1199 import registration_metadata
from test_mst_remote_mcp_1233 import qualified
from test_mst_remote_mcp_1234 import REDIRECT
def registered(refresh=True):
    q=qualified()
    b=registration_binding(q,REDIRECT,allow_refresh=refresh)
    i=prepare_registration(b)
    obj=dict(registration_metadata(b),client_id="fictional-dnse")
    return q,i,json.dumps(obj).encode()
def token_policy():
    q,i,b=registered()
    return registered_token_policy(q,i,201,"application/json",b,requested_scopes="fictional.read",allow_refresh=True)
class ScopeBindingTests(unittest.TestCase):
    def test_scoped_binding(self):
        p=token_policy()
        self.assertEqual(p.client.provider,"DNSE")
        self.assertTrue(p.allow_refresh)
        q,i,b=registered(False)
        with self.assertRaises(QualificationDenied):
            registered_token_policy(q,i,201,"application/json",b,requested_scopes="fictional.read",allow_refresh=True)
        with self.assertRaises(ValueError):
            registered_token_policy(q,i,201,"application/json",b,requested_scopes="",allow_refresh=False)
