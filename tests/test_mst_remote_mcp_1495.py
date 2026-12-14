import json
import unittest
from scripts.mst_remote_mcp_token1179 import TokenDenied, token_response, extract_tokens, TokenPolicy
from test_mst_remote_mcp_1170 import fixture_client

class UnsupportedCredentialTests(unittest.TestCase):
    def test_unreviewed_credential_roles_denied(self):
        p = TokenPolicy(fixture_client(),"market.read",False)
        valid = {"access_token":"fake","token_type":"Bearer"}
        self.assertEqual(extract_tokens(valid,p).access_token,"fake")
        for key in ("id_token","issued_token_type"):
            invalid = dict(valid, **{key:"fictional"})
            with self.assertRaisesRegex(TokenDenied,"TOKEN_CREDENTIAL_UNSUPPORTED"):
                token_response(json.dumps(invalid).encode())
            with self.assertRaisesRegex(TokenDenied,"TOKEN_CREDENTIAL_UNSUPPORTED"):
                extract_tokens(invalid,p)
