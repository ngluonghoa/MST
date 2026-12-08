import unittest
import json
from scripts.mst_remote_mcp_dnse1229 import *
from test_mst_remote_mcp_1229 import observation
HOST="https://mcp.dnse.com.vn"
def raw():
    r={"resource":HOST+"/mcp","authorization_servers":[HOST]}
    a={"issuer":HOST,"authorization_endpoint":HOST+"/authorize","token_endpoint":HOST+"/token",
       "registration_endpoint":HOST+"/register","grant_types_supported":["authorization_code","refresh_token"],
       "response_types_supported":["code"],"code_challenge_methods_supported":["S256"],
       "token_endpoint_auth_methods_supported":["none"]}
    return r,a
def qualified():
    r,a=raw()
    return qualify_metadata(observation(),json.dumps(r).encode(),json.dumps(a).encode())
class QualificationTests(unittest.TestCase):
    def test_match_and_drift(self):
        self.assertTrue(qualified().capabilities.refresh_token)
        r,a=raw()
        a["grant_types_supported"]=["authorization_code"]
        with self.assertRaises(QualificationDenied):
            qualify_metadata(observation(),json.dumps(r).encode(),json.dumps(a).encode())
        r["resource"]="https://example.org/mcp"
        with self.assertRaises(QualificationDenied):
            qualify_metadata(observation(),json.dumps(r).encode(),json.dumps(a).encode())
