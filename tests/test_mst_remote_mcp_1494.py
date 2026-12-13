import json
import unittest
from scripts.mst_remote_mcp_token1179 import TokenDenied, token_response, extract_tokens, TokenPolicy
from test_mst_remote_mcp_1170 import fixture_client

class TokenErrorFieldsTests(unittest.TestCase):
    def test_partial_error_envelope_never_yields_tokens(self):
        p = TokenPolicy(fixture_client(),"market.read",False)
        valid = {"access_token":"fake","token_type":"Bearer"}
        self.assertEqual(token_response(json.dumps(valid).encode()),valid)
        for key in ("error_description","error_uri"):
            invalid = dict(valid, **{key:"denied"})
            with self.assertRaisesRegex(TokenDenied,"TOKEN_RESPONSE_AMBIGUOUS"):
                token_response(json.dumps(invalid).encode())
            with self.assertRaisesRegex(TokenDenied,"TOKEN_RESPONSE_AMBIGUOUS"):
                extract_tokens(invalid,p)
            with self.assertRaisesRegex(TokenDenied,"TOKEN_GRANT_DENIED"):
                token_response(json.dumps({key:"denied"}).encode())
