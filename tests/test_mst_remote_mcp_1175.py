import unittest

from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, new_session, callback_parameters
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW

class CallbackParametersTests(unittest.TestCase):
    def test_exact_and_duplicates(self):
        s=new_session(fixture_client(),NOW)
        u=s.client.redirect_uri
        self.assertEqual(callback_parameters(s,u+"?code=abc&state="+s.state)["code"],"abc")
        for bad in (u+"x?code=abc",u+"?code=a&code=b",u+"?code=%ZZ",u+"?code=%0A",
                    u+"?code=a#fragment",u+"?extra=x",u+"?code="):
            with self.assertRaises(OAuthDenied):
                callback_parameters(s,bad)

