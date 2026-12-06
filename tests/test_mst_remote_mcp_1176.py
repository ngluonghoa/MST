import unittest

from urllib.parse import urlencode
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, new_session, validate_callback
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW

class CallbackResultTests(unittest.TestCase):
    def test_binding_and_error_redaction(self):
        s=new_session(fixture_client(),NOW)
        p={"state":s.state,"iss":s.client.issuer,"code":"fictional-code"}
        def url(d):return s.client.redirect_uri+"?"+urlencode(d)
        result=validate_callback(s,url(p),NOW)
        self.assertNotIn("fictional-code",repr(result))
        for changes in ({"state":"a"*43},{"iss":"https://evil.test"},{"error":"denied"}):
            with self.assertRaises(OAuthDenied):
                validate_callback(s,url(dict(p,**changes)),NOW)
        no_issuer={k:v for k,v in p.items() if k!="iss"}
        with self.assertRaises(OAuthDenied):
            validate_callback(s,url(no_issuer),NOW)
        self.assertEqual(validate_callback(s,url(no_issuer),NOW,require_issuer=False).code,p["code"])

