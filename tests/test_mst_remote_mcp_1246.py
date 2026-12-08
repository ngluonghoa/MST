import unittest
import json
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1244 import bundle

def qualified(name="VCBS"):
    b=bundle()
    o=observed_provider(b,name)
    p=json.loads(b.body)["providers"][1 if name=="DNSE" else 2]["projection"]
    return qualify_observed(o,o.resource_url,canonical_bytes(p["resource"]),
                            o.authorization_url,canonical_bytes(p["authorization"]))

class ProjectionDriftTests(unittest.TestCase):
    def test_exact_selected_urls_and_capabilities(self):
        q=qualified()
        o=q.observed
        self.assertEqual(require_qualified(q),q)
        with self.assertRaises(ObservedDenied):
            qualify_observed(o,o.resource_url+"/",q.resource,o.authorization_url,q.authorization)
        a=json.loads(q.authorization)
        a["token_endpoint"]="https://ai.vcbs.com.vn/api/oauth/other"
        with self.assertRaises(ObservedDenied):
            qualify_observed(o,o.resource_url,q.resource,o.authorization_url,canonical_bytes(a))
        a=json.loads(q.authorization)
        a["grant_types_supported"].append("refresh_token")
        with self.assertRaises(ObservedDenied):
            qualify_observed(o,o.resource_url,q.resource,o.authorization_url,canonical_bytes(a))
