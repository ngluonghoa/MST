import unittest
import json
from urllib.parse import urlencode
from dataclasses import replace
from scripts.mst_remote_mcp_dnse1229 import *
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW
def callback(i):
    return i.policy.client.redirect_uri+"?"+urlencode({"state":i.session.state,"iss":i.policy.client.issuer,"code":"fictional-code"})
def body(access="fictional-access",refresh="fictional-refresh"):
    return json.dumps({"access_token":access,"refresh_token":refresh,"scope":"fictional.read","token_type":"Bearer","expires_in":120}).encode()
def lease():
    i=prepare_dnse_authorization(token_policy(),NOW)
    g=DnseCodeGuard(i,NOW)
    return g.complete(g.begin(callback(i),NOW),body(),NOW)
class CodeGuardTests(unittest.TestCase):
    def test_exact_one_use(self):
        i=prepare_dnse_authorization(token_policy(),NOW)
        g=DnseCodeGuard(i,NOW)
        p=g.begin(callback(i),NOW)
        with self.assertRaises(QualificationDenied):
            g.complete(replace(p),body(),NOW)
        self.assertEqual(g.complete(p,body(),NOW).generation,0)
        with self.assertRaises(QualificationDenied):
            g.complete(p,body(),NOW)
    def test_ambiguous_and_failed_response_terminal(self):
        for abandon in (False,True):
            i=prepare_dnse_authorization(token_policy(),NOW)
            g=DnseCodeGuard(i,NOW)
            p=g.begin(callback(i),NOW)
            if abandon:
                g.abandon_ambiguous(p)
            else:
                with self.assertRaises(ValueError):
                    g.complete(p,b"{}",NOW)
            with self.assertRaises(QualificationDenied):
                g.begin(callback(i),NOW)
