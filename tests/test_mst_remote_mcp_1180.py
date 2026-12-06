import unittest

from dataclasses import replace
from urllib.parse import parse_qs, urlsplit
from scripts.mst_remote_mcp_oauth1169 import new_session, CallbackCode
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, scoped_authorization_url, scoped_code_exchange
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW

class ScopedIntentTests(unittest.TestCase):
    def test_exact_scope_and_binding(self):
        c=fixture_client()
        p=TokenPolicy(c,"market.read",False)
        s=new_session(c,NOW)
        self.assertEqual(parse_qs(urlsplit(scoped_authorization_url(p,s,NOW)).query)["scope"],["market.read"])
        self.assertNotIn("scope",parse_qs(scoped_code_exchange(p,CallbackCode(s,"fake"),NOW).body.decode()))
        other=TokenPolicy(replace(c,client_id="other"),"market.read",False)
        with self.assertRaises(TokenDenied):
            scoped_authorization_url(other,s,NOW)
        with self.assertRaises(TokenDenied):
            scoped_code_exchange(other,CallbackCode(s,"fake"),NOW)

