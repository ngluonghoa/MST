import unittest

from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, extract_tokens
from test_mst_remote_mcp_1170 import fixture_client

class SecretTokenTests(unittest.TestCase):
    def test_redaction_and_roles(self):
        p=TokenPolicy(fixture_client(),"market.read",True)
        r=extract_tokens({"token_type":"bearer","access_token":"fake-access","refresh_token":"fake-refresh"},p)
        self.assertNotIn("fake-",repr(r))
        for obj in ({"token_type":"Basic","access_token":"fake"},
                    {"token_type":"Bearer","access_token":"a\nb"},
                    {"token_type":"Bearer","access_token":"fake","refresh_token":"fake"}):
            with self.assertRaises(TokenDenied):
                extract_tokens(obj,p)
        with self.assertRaises(TokenDenied):
            extract_tokens({"token_type":"Bearer","access_token":"a","refresh_token":"b"},
                           TokenPolicy(p.client,"market.read",False))

