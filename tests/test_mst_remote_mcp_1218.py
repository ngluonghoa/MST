import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import *
P=remote_provider("SSI")
HOST="https://mcp.ssi.com.vn"
URL=HOST+"/.well-known/oauth-protected-resource"

class MismatchTests(unittest.TestCase):
    def test_diagnostic_no_authority_or_value(self):
        for candidate,category in ((HOST+"/","TRAILING_SLASH_VARIANT"),("https://secret.example/path","OTHER_OR_MISSING"),(None,"OTHER_OR_MISSING")):
            def reader(url,p):
                if "oauth-protected-resource" in url:
                    return {"resource":p.resource,"authorization_servers":[HOST]}
                return {"issuer":candidate}
            r=discover_provider("SSI",reader)
            self.assertEqual(r["status"],"HOLD")
            self.assertEqual(r["reason"],"ISSUER_IDENTITY_MISMATCH")
            self.assertEqual(r["issuer_mismatch_category"],category)
            self.assertNotIn("secret.example",str(r))
            self.assertFalse(r["authenticated"])
