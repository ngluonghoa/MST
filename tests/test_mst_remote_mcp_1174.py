import unittest

from urllib.parse import urlsplit, parse_qs
from scripts.mst_remote_mcp_oauth1169 import new_session, authorization_url, pkce_challenge
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW

class AuthorizationUrlTests(unittest.TestCase):
    def test_exact_parameters(self):
        c=fixture_client()
        s=new_session(c,NOW)
        u=urlsplit(authorization_url(s,NOW))
        self.assertEqual(u.scheme+"://"+u.netloc+u.path,c.authorization_endpoint)
        self.assertEqual(parse_qs(u.query),{"response_type":["code"],"client_id":[c.client_id],
            "redirect_uri":[c.redirect_uri],"state":[s.state],
            "code_challenge":[pkce_challenge(s.verifier)],"code_challenge_method":["S256"],
            "resource":[c.resource]})

