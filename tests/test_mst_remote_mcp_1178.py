import unittest

from datetime import timedelta
from urllib.parse import parse_qs, urlencode
from scripts.mst_remote_mcp_oauth1169 import CallbackConsumer, OAuthDenied, new_session, prepare_code_exchange
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW

class CodeExchangeIntentTests(unittest.TestCase):
    def test_exact_form_and_no_secrets_repr(self):
        c=fixture_client()
        s=new_session(c,NOW)
        url=c.redirect_uri+"?"+urlencode({"state":s.state,"iss":c.issuer,"code":"fictional-code"})
        result=CallbackConsumer(s).consume(url,NOW)
        intent=prepare_code_exchange(result,NOW)
        self.assertEqual(intent.endpoint,c.token_endpoint)
        self.assertEqual(parse_qs(intent.body.decode()),{"grant_type":["authorization_code"],
            "code":["fictional-code"],"redirect_uri":[c.redirect_uri],"client_id":[c.client_id],
            "code_verifier":[s.verifier],"resource":[c.resource]})
        self.assertNotIn(s.verifier,repr(intent))
        self.assertNotIn("fictional-code",repr(intent))
        with self.assertRaises(OAuthDenied):
            prepare_code_exchange(result,s.expires_at+timedelta(seconds=1))

