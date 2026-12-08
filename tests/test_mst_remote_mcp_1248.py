import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1246 import qualified
from test_mst_remote_mcp_1247 import REDIRECT

def registered(name="VCBS", refresh=False):
    g=ObservedRegistrationGuard(qualified(name),REDIRECT,allow_refresh=refresh)
    i=g.begin()
    r=decode_metadata(i.body)
    r["client_id"]="fictional-client"
    return g.complete(i,201,"application/json",canonical_bytes(r))

class ObservedClientTests(unittest.TestCase):
    def test_registration_guard_and_endpoint_binding(self):
        c=registered()
        self.assertEqual(require_client(c),c)
        with self.assertRaises(ObservedDenied):
            require_client(replace(c,client=replace(c.client,token_endpoint="https://ai.vcbs.com.vn/other")))
        g=ObservedRegistrationGuard(qualified(),REDIRECT)
        i=g.begin()
        g.abandon_ambiguous(i)
        with self.assertRaises(ValueError):
            g.complete(i,201,"application/json",b"{}")
